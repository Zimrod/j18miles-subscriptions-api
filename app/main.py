from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime, timedelta
import supabase
import os

app = FastAPI()

# Add CORS middleware - THIS IS CRITICAL
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000", 
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001"
    ],  # Your React development server
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods including OPTIONS
    allow_headers=["*"],  # Allows all headers
)

class SubscriptionRequest(BaseModel):
    owner_id: str
    tier: str
    status: str
    max_groups: int
    max_members_per_group: int
    max_messages_per_cycle: int
    billing_period: str
    plan_name: str
    price: str

@app.post("/subscribe")
async def create_subscription(request: SubscriptionRequest):
    try:
        print(f"Received subscription request: {request.dict()}")
        
        supabase_client = supabase.create_client(
            supabase_url=os.getenv("SUPABASE_URL"),
            supabase_key=os.getenv("SUPABASE_KEY")
        )
        
        # Calculate dates
        start_date = datetime.now()
        if request.billing_period == "monthly":
            end_date = start_date + timedelta(days=30)
        else:
            end_date = start_date + timedelta(days=365)
        
        subscription_data = {
            "owner_id": request.owner_id,
            "tier": request.tier,
            "status": request.status,
            "max_groups": request.max_groups,
            "max_members_per_group": request.max_members_per_group,
            "max_messages_per_cycle": request.max_messages_per_cycle,
            "billing_cycle": request.billing_period,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat()
        }
        
        print(f"Attempting to insert subscription: {subscription_data}")
        
        response = supabase_client.table('subscriptions').insert(subscription_data).execute()
        
        print(f"Supabase response: {response}")
        
        if not response.data:
            return {
                "success": False,
                "error": "No data returned from Supabase insert",
                "details": str(response)
            }
        
        return {
            "success": True,
            "subscription_id": response.data[0]['id'],
            "message": "Subscription created successfully"
        }
        
    except Exception as e:
        print(f"Error in subscription creation: {str(e)}")
        return {
            "success": False,
            "error": f"Internal server error: {str(e)}"
        }

# Add the initiate-payment endpoint placeholder
class PaymentRequest(BaseModel):
    amount: float
    currency: str
    customer_email: str
    customer_name: str
    subscription_id: str
    owner_id: str
    plan_name: str
    billing_period: str
    return_url: str
    cancel_url: str

@app.post("/api/initiate-payment")
async def initiate_payment(request: PaymentRequest):
    """
    PLACEHOLDER: Replace with actual Absa payment gateway integration
    """
    try:
        # Simulate payment gateway response
        print(f"Payment request for {request.amount} {request.currency}")
        print(f"Customer: {request.customer_name} ({request.customer_email})")
        print(f"Plan: {request.plan_name} ({request.billing_period})")
        
        # Simulate successful payment initiation
        return {
            "success": True,
            "payment_url": f"{request.return_url}",
            "payment_id": f"pay_{datetime.now().timestamp()}",
            "message": "Payment initiated successfully"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Payment initiation failed: {str(e)}"
        }

# Root endpoint
@app.get("/")
async def root():
    return {"message": "Server is running"}

# Check owner endpoint
@app.get("/check-owner/{owner_id}")
async def check_owner(owner_id: str):
    try:
        supabase_client = supabase.create_client(
            supabase_url=os.getenv("SUPABASE_URL"),
            supabase_key=os.getenv("SUPABASE_KEY")
        )
        
        response = supabase_client.table('group_owners')\
            .select('*')\
            .eq('id', owner_id)\
            .execute()
        
        return {
            "exists": len(response.data) > 0,
            "user": response.data[0] if response.data else None
        }
        
    except Exception as e:
        return {"error": str(e)}