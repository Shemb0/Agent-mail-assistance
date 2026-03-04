from src.graph.email_graph import EmailSupportGraph
from src.state import Email
import warnings
warnings.filterwarnings("ignore")

def main():
    print("Starting Langgraph Email Support Workflow")
    inital_state = {
        "current_email":{
            "id": "",
            "subject": "",
            "sender": "",
            "date": "",
            "body": ""
        },
        "emai_category" : ""
    }

    workflow = EmailSupportGraph()
    graph = workflow.graph
    for output in graph.stream(inital_state):
        for _, value in output.items():
            current_email = value.get("current_email", "")
            if isinstance(current_email, Email) and value.get("email_category"):
                        print("EMAIL:")
                        print(current_email.body)
                        print("\nCATEGORÍA:")
                        print(value["email_category"])

if __name__ == "__main__":
    main()
