import json
from app.services.indexer import (
    index_job_aid,
    index_procedure,
    index_failure_mode,
    delete_embeddings,
    reindex_all
)

def lambda_handler(event, context):
    try:
        print(f"Indexer event: {json.dumps(event)}")

        action = event.get("action")
        source_type = event.get("source_type")
        source_id = event.get("source_id")
        company_id = event.get("company_id")

        # Manual full reindex
        if action == "reindex_all":
            company_id = event.get("company_id")
            result = reindex_all(company_id)
            return {"statusCode": 200, "body": json.dumps(result)}

        # Validate required fields
        if not all([action, source_type, source_id, company_id]):
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Missing required fields: action, source_type, source_id, company_id"})
            }

        # Delete embeddings
        if action == "delete":
            delete_embeddings(source_id, company_id)
            return {"statusCode": 200, "body": json.dumps({"message": f"Deleted embeddings for {source_type} {source_id}"})}

        # Upsert embeddings
        if action in ["create", "update"]:
            if source_type == "job_aid":
                index_job_aid(source_id, company_id)
            elif source_type == "procedure":
                index_procedure(source_id, company_id)
            elif source_type == "failure_mode":
                index_failure_mode(source_id, company_id)
            else:
                return {"statusCode": 400, "body": json.dumps({"error": f"Unknown source_type: {source_type}"})}

            return {"statusCode": 200, "body": json.dumps({"message": f"Indexed {source_type} {source_id}"})}

        return {"statusCode": 400, "body": json.dumps({"error": f"Unknown action: {action}"})}

    except Exception as e:
        print(f"Indexer error: {str(e)}")
        return {"statusCode": 500, "body": json.dumps({"error": str(e)})}