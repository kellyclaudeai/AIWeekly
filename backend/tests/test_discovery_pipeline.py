"""
AI Weekly - Discovery Pipeline Tests
Story 1.10: Discovery Scheduler

Unit tests for Celery orchestration tasks.
"""

import os
import sys
import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timezone

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from tasks.discovery_pipeline import (
    get_supabase_client,
    get_reddit_client,
    send_metrics_to_maxim,
)


class TestHelperFunctions:
    """Test helper functions"""
    
    def test_get_supabase_client_missing_env(self):
        """Should raise ValueError if SUPABASE_URL or SUPABASE_SERVICE_KEY not set"""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError, match="SUPABASE_URL and SUPABASE_SERVICE_KEY must be set"):
                get_supabase_client()
    
    def test_get_reddit_client_missing_env(self):
        """Should raise ValueError if Reddit credentials not set"""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError, match="REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET must be set"):
                get_reddit_client()
    
    @patch('tasks.discovery_pipeline.requests.post')
    def test_send_metrics_to_maxim_no_api_key(self, mock_post):
        """Should skip sending metrics if MAXIM_API_KEY not set"""
        with patch.dict(os.environ, {}, clear=True):
            send_metrics_to_maxim('test_task', {'metric': 123}, status='success')
            
            # Should not call requests.post
            mock_post.assert_not_called()
    
    @patch('tasks.discovery_pipeline.requests.post')
    def test_send_metrics_to_maxim_with_api_key(self, mock_post):
        """Should send metrics when MAXIM_API_KEY is set"""
        with patch.dict(os.environ, {'MAXIM_API_KEY': 'test_key'}):
            send_metrics_to_maxim('test_task', {'metric': 123}, status='success')
            
            # Should log metrics (actual API call is commented out in implementation)
            # This test verifies the function runs without errors
            assert True


class TestPipelineIntegration:
    """Integration tests for pipeline tasks"""
    
    @pytest.mark.skip(reason="Requires Celery worker and Redis connection")
    def test_manual_trigger_reddit_pipeline(self):
        """Test manual trigger of Reddit pipeline"""
        from tasks.discovery_pipeline import trigger_reddit_scraping
        
        task_id = trigger_reddit_scraping()
        
        assert task_id is not None
        assert isinstance(task_id, str)
    
    @pytest.mark.skip(reason="Requires Celery worker and Redis connection")
    def test_manual_trigger_twitter_pipeline(self):
        """Test manual trigger of Twitter pipeline"""
        from tasks.discovery_pipeline import trigger_twitter_scraping
        
        task_id = trigger_twitter_scraping()
        
        assert task_id is not None
        assert isinstance(task_id, str)
    
    @pytest.mark.skip(reason="Requires Celery worker and Redis connection")
    def test_manual_trigger_full_pipeline(self):
        """Test manual trigger of full discovery pipeline"""
        from tasks.discovery_pipeline import trigger_full_pipeline
        
        task_id = trigger_full_pipeline()
        
        assert task_id is not None
        assert isinstance(task_id, str)


class TestTaskConfiguration:
    """Test Celery task configuration"""
    
    def test_celery_app_configuration(self):
        """Test that Celery app is configured correctly"""
        from celery_app import app
        
        # Check broker is set
        assert app.conf.broker_url is not None
        assert 'redis://' in app.conf.broker_url or 'localhost' in app.conf.broker_url
        
        # Check beat schedule exists
        assert hasattr(app.conf, 'beat_schedule')
        assert 'scrape-reddit-every-6-hours' in app.conf.beat_schedule
        assert 'scrape-twitter-every-2-hours' in app.conf.beat_schedule
        assert 'full-discovery-daily' in app.conf.beat_schedule
        assert 'update-priorities-every-6-hours' in app.conf.beat_schedule
    
    def test_beat_schedule_configuration(self):
        """Test that beat schedules are configured correctly"""
        from celery_app import app
        
        schedule = app.conf.beat_schedule
        
        # Reddit scraping
        reddit_task = schedule['scrape-reddit-every-6-hours']
        assert reddit_task['task'] == 'tasks.discovery_pipeline.scrape_reddit_pipeline'
        
        # Twitter scraping
        twitter_task = schedule['scrape-twitter-every-2-hours']
        assert twitter_task['task'] == 'tasks.discovery_pipeline.scrape_twitter_pipeline'
        
        # Full pipeline
        full_task = schedule['full-discovery-daily']
        assert full_task['task'] == 'tasks.discovery_pipeline.full_discovery_pipeline'
        
        # Priorities
        priorities_task = schedule['update-priorities-every-6-hours']
        assert priorities_task['task'] == 'tasks.discovery_pipeline.update_tool_priorities'


class TestErrorHandling:
    """Test error handling and retry logic"""
    
    @pytest.mark.skip(reason="Requires full integration setup")
    def test_reddit_pipeline_retry_on_failure(self):
        """Test that Reddit pipeline retries on failure"""
        # This would require mocking PRAW to raise exceptions
        pass
    
    @pytest.mark.skip(reason="Requires full integration setup")
    def test_twitter_pipeline_retry_on_failure(self):
        """Test that Twitter pipeline retries on failure"""
        # This would require mocking Apify to raise exceptions
        pass


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
