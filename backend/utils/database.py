"""
AI Weekly - Database Utilities
Story 1.6: Manual Submission Form - Backend API

Database connection and query utilities for Supabase PostgreSQL.
"""

import os
import logging
from typing import Optional, Dict, Any
from supabase import create_client, Client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class Database:
    """
    Database connection manager for Supabase.
    
    Provides methods for querying and inserting tools.
    """
    
    def __init__(self):
        """Initialize Supabase client with service role credentials."""
        self.url = os.getenv("SUPABASE_URL")
        self.key = os.getenv("SUPABASE_SERVICE_KEY")
        
        if not self.url or not self.key:
            raise ValueError(
                "SUPABASE_URL and SUPABASE_SERVICE_KEY must be set in environment"
            )
        
        self.client: Client = create_client(self.url, self.key)
        logger.info("Database connection initialized")
    
    async def find_duplicate_by_url(self, normalized_url: str) -> Optional[Dict[str, Any]]:
        """
        Check if a tool with the same URL already exists.
        
        Args:
            normalized_url: Normalized URL to check
            
        Returns:
            Existing tool dict if found, None otherwise
        """
        try:
            # Query for tool with matching URL
            # Note: We need to normalize URLs in the database too for accurate comparison
            # For now, we'll do a simple exact match and rely on client-side normalization
            response = self.client.table('tools').select('id, slug, name, url, status').eq('url', normalized_url).limit(1).execute()
            
            if response.data and len(response.data) > 0:
                logger.info(f"Found duplicate tool: {response.data[0]['name']} (ID: {response.data[0]['id']})")
                return response.data[0]
            
            return None
            
        except Exception as e:
            logger.error(f"Error checking for duplicate URL: {e}")
            raise
    
    async def insert_tool(self, tool_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Insert a new tool into the database.
        
        Args:
            tool_data: Dictionary of tool fields
            
        Returns:
            Inserted tool data with generated ID
        """
        try:
            response = self.client.table('tools').insert(tool_data).execute()
            
            if response.data and len(response.data) > 0:
                inserted_tool = response.data[0]
                logger.info(f"Tool inserted successfully: {inserted_tool['name']} (ID: {inserted_tool['id']})")
                return inserted_tool
            else:
                raise Exception("No data returned from insert operation")
                
        except Exception as e:
            logger.error(f"Error inserting tool: {e}")
            raise
    
    async def get_tool_by_slug(self, slug: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a tool by its slug.
        
        Args:
            slug: URL-friendly slug
            
        Returns:
            Tool dict if found, None otherwise
        """
        try:
            response = self.client.table('tools').select('*').eq('slug', slug).limit(1).execute()
            
            if response.data and len(response.data) > 0:
                return response.data[0]
            
            return None
            
        except Exception as e:
            logger.error(f"Error retrieving tool by slug: {e}")
            raise


# Global database instance
db = Database()
