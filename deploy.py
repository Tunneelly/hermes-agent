# deploy.py
#!/usr/bin/env python3
"""
Deployment script for Predictive Maintenance Assistant.
Run this to deploy to Hermes Agent ecosystem.
"""
import os
import sys
import shutil
import subprocess
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DeploymentManager:
    """Manages deployment to Hermes Agent."""
    
    def __init__(self, project_path: str = "."):
        self.project_path = Path(project_path).absolute()
        self.hermes_path = self.project_path / ".hermes"
        
    def setup_environment(self):
        """Set up Python environment and dependencies."""
        logger.info("Setting up environment...")
        
        # Create virtual environment
        subprocess.run([sys.executable, "-m", "venv", ".venv"], check=True)
        
        # Install dependencies
        requirements = self.project_path / "requirements.txt"
        if requirements.exists():
            pip_path = self.project_path / ".venv" / "bin" / "pip"
            subprocess.run([str(pip_path), "install", "-r", str(requirements)], check=True)
        
        logger.info("Environment setup complete")
    
    def install_hermes_agent(self):
        """Install Hermes Agent if not already installed."""
        logger.info("Installing Hermes Agent...")
        
        try:
            # Try to import hermes_agent
            import hermes_agent
            logger.info("Hermes Agent already installed")
        except ImportError:
            # Install from GitHub
            subprocess.run([
                sys.executable, "-m", "pip", "install",
                "git+https://github.com/NousResearch/hermes-agent.git"
            ], check=True)
            logger.info("Hermes Agent installed successfully")
    
    def configure_hermes(self):
        """Configure Hermes Agent for this project."""
        logger.info("Configuring Hermes Agent...")
        
        # Create .hermes directory
        self.hermes_path.mkdir(exist_ok=True)
        
        # Copy configuration files
        config_files = ["hermes_config.yaml", "skills.json", "tools.json"]
        for file in config_files:
            src = self.project_path / file
            if src.exists():
                dst = self.hermes_path / file
                shutil.copy2(src, dst)
                logger.info(f"Copied {file} to Hermes config")
        
        # Create skill definition
        self.create_skill_definition()
        
        logger.info("Hermes configuration complete")
    
    def create_skill_definition(self):
        """Create skill definition for Hermes."""
        skill_def = {
            "name": "predictive_maintenance",
            "version": "1.0.0",
            "description": "AI-driven predictive maintenance for engines",
            "author": "Your Name",
            "entry_point": "src.main:PredictiveMaintenanceAgent",
            "tools": [
                "collect_sensor_data",
                "analyze_engine_health",
                "get_engine_status",
                "simulate_failure_scenario",
                "check_oil_health",
                "analyze_vibration_patterns",
                "predict_failure_timeline",
                "generate_maintenance_report"
            ],
            "scheduled_tasks": [
                {
                    "name": "periodic_health_check",
                    "schedule": "*/15 * * * *",  # Every 15 minutes
                    "tool": "analyze_engine_health"
                },
                {
                    "name": "daily_report",
                    "schedule": "0 8 * * *",  # 8 AM daily
                    "tool": "generate_maintenance_report",
                    "args": {"period_days": 1}
                }
            ],
            "dependencies": [
                "numpy",
                "pandas",
                "scikit-learn",
                "torch"  # If using PyTorch
            ]
        }
        
        import json
        skill_file = self.hermes_path / "skills" / "predictive_maintenance.json"
        skill_file.parent.mkdir(exist_ok=True)
        
        with open(skill_file, 'w') as f:
            json.dump(skill_def, f, indent=2)
        
        logger.info("Skill definition created")
    
    def test_deployment(self):
        """Test the deployment."""
        logger.info("Testing deployment...")
        
        try:
            # Test imports
            test_code = """
import sys
sys.path.insert(0, '.')
from src.main import PredictiveMaintenanceAgent
print("✓ PredictiveMaintenanceAgent imported successfully")
            """
            
            subprocess.run([
                sys.executable, "-c", test_code
            ], check=True, cwd=self.project_path)
            
            logger.info("Deployment test passed")
            return True
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Deployment test failed: {e}")
            return False
    
    def deploy(self):
        """Run complete deployment."""
        logger.info("Starting deployment...")
        
        try:
            self.setup_environment()
            self.install_hermes_agent()
            self.configure_hermes()
            
            if self.test_deployment():
                logger.info("✅ Deployment successful!")
                logger.info("\nNext steps:")
                logger.info("1. Configure Nous Portal credentials")
                logger.info("2. Run: hermes gateway setup")
                logger.info("3. Run: hermes gateway")
                logger.info("4. Your agent will be available via CLI and configured messaging platforms")
            else:
                logger.error("❌ Deployment failed tests")
                sys.exit(1)
                
        except Exception as e:
            logger.error(f"❌ Deployment failed: {e}")
            sys.exit(1)

if __name__ == "__main__":
    deployer = DeploymentManager()
    deployer.deploy()
