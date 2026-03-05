from src.graph.email_graph import EmailSupportGraph
from src.state import Email
import warnings
warnings.filterwarnings("ignore")

def main():
    print("Starting Langgraph Email Support Workflow")

    initial_state = {
        "current_email": {
            "id": "",
            "subject": "",
            "sender": "",
            "date": "",
            "body": ""
        },
        "email_category": "",
        "email_response": "",
        "messages": ""
    }

    workflow = EmailSupportGraph()
    graph = workflow.graph

    final_email = None
    final_query = None
    final_response = None
    final_category = None

    for output in graph.stream(initial_state):
        for _, value in output.items():
            current_email = value.get("current_email")
            email_category = value.get("email_category")

            messages = value.get("messages")

            # 🔥 Manejo robusto: lista o AIMessage
            if isinstance(messages, list):
                user_query = messages[0] if messages else ""
            else:
                user_query = getattr(messages, "content", "")

            ai_response = value.get("email_response", "")

            if isinstance(current_email, Email) and email_category and ai_response:
                final_email = current_email.body
                final_query = user_query
                final_response = ai_response
                final_category = email_category

    if final_email:
        print("CONSULTA DEL USUARIO:")
        print(final_query)

        print("\nCUERPO DEL EMAIL:")
        print(final_email)

        print("\CARACTERISTICA:")
        print(final_category)

        print("\nRESPUESTA GENERADA:")
        print(final_response)

if __name__ == "__main__":
    main()