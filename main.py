#!/usr/bin/env python3
"""
MTG Master Suite - Main Application Entry Point

This is the main entry point for the MTG Master Suite application.
Run this file to start the application.

Usage:
    python main.py [options]

Options:
    --debug     Enable debug mode
    --config    Specify custom config file path
    --help      Show this help message
"""

import sys
import argparse
from pathlib import Path

# Add the src directory to Python path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="MTG Master Suite - Comprehensive Magic: The Gathering Application",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python main.py                    # Start with default settings
    python main.py --debug            # Start in debug mode
    python main.py --config my.env    # Use custom config file
        """
    )
    
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug mode with verbose logging"
    )
    
    parser.add_argument(
        "--config",
        type=str,
        default=".env",
        help="Path to configuration file (default: .env)"
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version="MTG Master Suite v0.1.0"
    )
    
    return parser.parse_args()

def main():
    """Main application entry point."""
    args = parse_arguments()
    
    try:
        # Import here to avoid import errors if dependencies aren't installed
        from mtg_master.utils.config import Config
        from mtg_master.ui.main_window import MainWindow
        
        # Initialize configuration
        config = Config(config_file=args.config, debug=args.debug)
        
        # Create and run the main application
        app = MainWindow(config)
        app.run()
        
    except ImportError as e:
        print(f"Error: Missing required dependencies. Please install requirements first.")
        print(f"Run: pip install -r requirements.txt")
        print(f"Details: {e}")
        sys.exit(1)
        
    except FileNotFoundError as e:
        print(f"Error: Configuration file not found: {args.config}")
        print(f"Copy env_template.txt to .env and configure your API keys")
        print(f"Details: {e}")
        sys.exit(1)
        
    except Exception as e:
        print(f"Error starting application: {e}")
        if args.debug:
            import traceback
            traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
