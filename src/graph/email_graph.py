from langgraph.graph import START, StateGraph,END
from ..nodes import NODES
from ..state import GraphState
from langgraph.prebuilt import ToolNode,tools_condition
from ..utils.rag_utils import get_retriever_tool


class EmailSupportGraph:
    def __init__(self):
        workflow = StateGraph(GraphState)
        workflow.add_node("load_email",NODES["email_listener"])
        workflow.add_node("categorizer_email", NODES["email_categorizer"])
        workflow.add_node("query_or_email", NODES["query_or_email"])
        workflow.add_node("retriever", ToolNode([get_retriever_tool()]))
        workflow.add_node("email_writer_with_context", NODES["email_writer_with_context"])
        workflow.add_node("send_email", NODES["email_sender"])

        workflow.add_edge(START,"load_email")
        workflow.add_edge("load_email","categorizer_email")
        workflow.add_edge("categorizer_email", "query_or_email")
        
        workflow.add_conditional_edges(
            "query_or_email",
             tools_condition,
             {"tools": "retriever",
             END: "email_writer_with_context"})   

        workflow.add_edge("retriever","email_writer_with_context")
        workflow.add_edge("email_writer_with_context", "send_email")
        workflow.add_edge("send_email", END)


        self.graph = workflow.compile()

