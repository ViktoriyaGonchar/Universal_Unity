"""
API v1 router
"""
from fastapi import APIRouter
from app.api.v1.endpoints import (
    dev_tools,
    ai_automation,
    databases,
    frontend_ui,
    utilities,
    mobile,
    devops,
    security,
    ecommerce,
    education,
    media,
    social,
    productivity,
    games,
    analytics,
    microservices,
    blockchain,
    iot
)

api_router = APIRouter()

# Development Tools
api_router.include_router(
    dev_tools.router,
    prefix="/dev-tools",
    tags=["Development Tools"]
)

# AI & Automation
api_router.include_router(
    ai_automation.router,
    prefix="/ai-automation",
    tags=["AI & Automation"]
)

# Databases & Backend
api_router.include_router(
    databases.router,
    prefix="/databases",
    tags=["Databases & Backend"]
)

# Frontend & UI
api_router.include_router(
    frontend_ui.router,
    prefix="/frontend-ui",
    tags=["Frontend & UI"]
)

# Utilities
api_router.include_router(
    utilities.router,
    prefix="/utilities",
    tags=["Utilities"]
)

# Mobile Development
api_router.include_router(
    mobile.router,
    prefix="/mobile",
    tags=["Mobile Development"]
)

# DevOps
api_router.include_router(
    devops.router,
    prefix="/devops",
    tags=["DevOps"]
)

# Security
api_router.include_router(
    security.router,
    prefix="/security",
    tags=["Security"]
)

# E-commerce
api_router.include_router(
    ecommerce.router,
    prefix="/ecommerce",
    tags=["E-commerce"]
)

# Education
api_router.include_router(
    education.router,
    prefix="/education",
    tags=["Education"]
)

# Media & Content
api_router.include_router(
    media.router,
    prefix="/media",
    tags=["Media & Content"]
)

# Social Networks
api_router.include_router(
    social.router,
    prefix="/social",
    tags=["Social Networks"]
)

# Productivity
api_router.include_router(
    productivity.router,
    prefix="/productivity",
    tags=["Productivity"]
)

# Games
api_router.include_router(
    games.router,
    prefix="/games",
    tags=["Games"]
)

# Analytics
api_router.include_router(
    analytics.router,
    prefix="/analytics",
    tags=["Analytics"]
)

# Microservices
api_router.include_router(
    microservices.router,
    prefix="/microservices",
    tags=["Microservices"]
)

# Blockchain
api_router.include_router(
    blockchain.router,
    prefix="/blockchain",
    tags=["Blockchain"]
)

# IoT
api_router.include_router(
    iot.router,
    prefix="/iot",
    tags=["IoT"]
)

