## Step 0: Linking
gcloud init

## Step 1: Create Repository
gcloud artifacts repositories create repo-asistente-openasi-datapath \
    --repository-format docker \
    --project PROJECT_ID \
    --location us-central1

#Repository name just chosen, project must be the one we created in platform console

## Step 2: Create Application Image and Upload to Repository
gcloud builds submit --config=cloudbuild.yaml --project PROJECT_ID

## Step 3: Command to Deploy or Execute Image in Repository
gcloud run services replace service.yaml \
    --region us-central1 \
    --project PROJECT_ID

## Step 4: OPTIONAL, Grant Access Permissions to Application. THIS IS EXECUTED ONLY ONCE
gcloud run services set-iam-policy SERVICE_NAME gcr-service-policy.yaml \
    --region us-central1 \
    --project PROJECT_ID