# Project Structure

## Current Layout
```
.
├── .git/              # Git repository
├── .kiro/             # Kiro configuration and steering
│   └── steering/      # AI assistant guidance documents
├── .vscode/           # VS Code settings
└── [project files to be added]
```

## Recommended Structure (To Be Implemented)

### For Node.js/JavaScript Projects
```
.
├── src/               # Source code
│   ├── index.js       # Entry point
│   └── [modules]/     # Feature modules
├── tests/             # Test files
├── dist/              # Build output (generated)
├── node_modules/      # Dependencies (generated)
├── package.json       # Project metadata and scripts
├── tsconfig.json      # TypeScript config (if using TS)
├── .eslintrc          # Linter config
├── .prettierrc         # Code formatter config
├── .gitignore         # Git ignore rules
└── README.md          # Project documentation
```

### For Python Projects
```
.
├── src/               # Source code
│   └── [package]/     # Main package
├── tests/             # Test files
├── venv/              # Virtual environment (generated)
├── pyproject.toml     # Project config
├── requirements.txt   # Dependencies
├── .gitignore         # Git ignore rules
└── README.md          # Project documentation
```

## Conventions to Establish
- **Naming:** Define file/folder naming conventions (snake_case, camelCase, etc.)
- **Module organization:** How to organize features and modules
- **Test location:** Co-located with source or separate directory
- **Configuration:** Where to store environment configs and secrets
- **Documentation:** Where to place inline docs, API docs, etc.

## Key Directories
- `.kiro/` - Kiro configuration (do not modify without understanding impact)
- `.vscode/` - VS Code workspace settings
- `.git/` - Git repository metadata
