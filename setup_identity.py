    import os
    import sys
    from pathlib import Path

    # Add core to path so we can import setup
    sys.path.append(os.getcwd())

    import core.setup as setup
    import core.cosmic_void_logging as logging

    def initialize():
        print("🌌 Initializing CosmicVoidV1 Local Environment...")
        
        # 1. Ensure prompt files are bootstrapped to user/prompts/
        if setup.ensure_prompt_files():
            print("✅ Prompts bootstrapped to user/prompts/")
        
        # 2. Ensure chat defaults are bootstrapped
        if setup.ensure_chat_defaults():
            print("✅ Chat defaults initialized")
            
        # 3. Initialize history database
        if setup.ensure_chat_database():
            print("✅ SQLite history database created (cosmicvoidv1_history.db)")
            
        # 4. Create secrets directory path (won't be created until a secret is saved, but we check)
        config_dir = setup.get_config_dir()
        print(f"📂 Secrets will be stored in: {config_dir}")

        print("\n✨ Local initialization complete. Your 'user/' directory is ready.")

    if __name__ == "__main__":
        initialize()