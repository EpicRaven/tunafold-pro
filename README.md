# 🐟 TunaFold Pro

A modern, feature-rich PostgreSQL dashboard that eliminates the need for complex psql commands.

## Features

✨ **Modern Dark UI** - Sleek interface with teal/cyan accents  
🔧 **Query Builder** - Visual SQL generator for CRUD operations  
📊 **Performance Monitor** - Real-time slow query tracking and connection management  
👥 **User & Role Manager** - Create and manage database roles without SQL  
💾 **Backup & Restore** - One-click database backups  
📈 **Table Inspector** - View schema, indexes, and constraints at a glance  
⚡ **Query History** - Save and organize frequently-used queries  
🌙 **Dark/Light Theme** - Toggle between themes  

## Quick Start

### Prerequisites
- Python 3.10+
- PostgreSQL server binaries

### Installation

\`\`\`bash
git clone https://github.com/EpicRaven/tunafold-pro.git
cd tunafold-pro
bash install-t-fold-pro.sh
\`\`\`

### Running

\`\`\`bash
./t-fold-pro
\`\`\`

Then open **http://127.0.0.1:8800** in your browser.

## Usage

1. **Add an Instance** - Click "+ New Instance" to register a PostgreSQL server
2. **Select Database** - Choose a database from the sidebar
3. **Use Query Editor** - Write and execute SQL queries
4. **Inspect Tables** - View schema without writing queries
5. **Monitor Performance** - Track slow queries and connections

## Architecture

\`\`\`
tunafold-pro/
├── app.py                    # FastAPI backend
├── static/
│   └── index.html           # Frontend (HTML/CSS/JS)
├── logs/                    # Backups and logs
├── instances.json           # Instance configuration
├── requirements.txt         # Python dependencies
├── t-fold-pro              # Launcher script
└── install-t-fold-pro.sh   # Installation script
\`\`\`

## License

MIT License
