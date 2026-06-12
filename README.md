# AI Customer Support Platform 
AI customer support platform it is a backend system that handles the user conversation using AI agent.
here used langgraph and llm to genrate context response based on the conversation history. built with 
postgresql, jwt authentication and fast api for presistent message history

# Tech Stack
FastAPI - async first framework for higher concurency api requests
PostgreSQL - relational database for presistent conversation history
LangGraph - orchestrates the AI agent as sequential graph , ensuring the predictable execution with gurnatee termination via END
Groq - provides fast interface (llama-3.1-7b-instant)
Docker - containerizes PostgreSQL for local deployment
JWT - each request carries a signed token
Alembic - auto generates and applies database schema migration , keeping database synced with code

# Architecture Flow
User Request - credentials hashed with bcrypt and stored in db
UserLogin - credentials verified , with 30 mins expiry
Protected Request including jwt in authorization header 
UserCreate as conversation - linked to the user id
user sends message - langgraph agents runs sequential order
current user message is saved after the agent runs (to prevent duplicate context)
AI response returned to client