# Slither Setup Guide

This document explains how to ensure **Slither Static Analysis** remains functional in your deployment environment.

## Prerequisites

Slither requires:
1. **slither-analyzer** (Python package)
2. **solc** (Solidity compiler)

## Installation Steps

### 1. Install Slither
```bash
pip install slither-analyzer
```

### 2. Install solc-select (Solidity Compiler Manager)
```bash
pip install solc-select
```

### 3. Install and Activate Solidity Compiler
```bash
# Install version 0.8.20 (or your required version)
solc-select install 0.8.20

# Set as active version
solc-select use 0.8.20
```

### 4. Verify Installation
```bash
# Check Slither
slither --version

# Check solc
solc --version
```

Expected output:
- Slither: `0.11.3` (or later)
- solc: `Version: 0.8.20+commit...`

## Deployment Checklist

When deploying to a new environment (production, Docker, CI/CD):

- [ ] Install Python dependencies: `pip install -r requirements.txt`
- [ ] Install solc-select: `pip install solc-select`
- [ ] Install required solc version: `solc-select install 0.8.20`
- [ ] Activate solc version: `solc-select use 0.8.20`
- [ ] Verify: `slither --version && solc --version`

## Docker Setup (if applicable)

If using Docker, add to your `Dockerfile`:

```dockerfile
# Install Slither dependencies
RUN pip install slither-analyzer solc-select

# Install and configure Solidity compiler
RUN solc-select install 0.8.20 && \
    solc-select use 0.8.20
```

## Troubleshooting

**Issue**: `solc: command not found`
- **Solution**: Run `solc-select install 0.8.20 && solc-select use 0.8.20`

**Issue**: Slither analysis fails with "empty output"
- **Solution**: Verify solc is installed and active with `solc --version`

## Current Status ✅

- **Slither**: Installed (0.11.3)
- **solc-select**: Installed
- **Active solc version**: 0.8.20
- **Integration**: Active in `PatternDetector` agent
