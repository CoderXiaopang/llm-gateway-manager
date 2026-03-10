# LiteLLM Admin - Quick Start Guide

## Complete React Frontend with Bun + Vite + shadcn/ui

### Files Created

#### Configuration Files
- `/src/frontend/package.json` - Dependencies and scripts (Bun compatible)
- `/src/frontend/vite.config.ts` - Vite configuration with API proxy
- `/src/frontend/tsconfig.json` - TypeScript configuration
- `/src/frontend/tsconfig.node.json` - Node TypeScript config
- `/src/frontend/tailwind.config.js` - Tailwind CSS configuration
- `/src/frontend/postcss.config.js` - PostCSS configuration
- `/src/frontend/.eslintrc.cjs` - ESLint configuration

#### Entry Files
- `/src/frontend/index.html` - HTML entry point
- `/src/frontend/src/main.tsx` - React entry point
- `/src/frontend/src/App.tsx` - Router configuration
- `/src/frontend/src/index.css` - Tailwind global styles

#### Core Components
- `/src/frontend/src/components/Layout.tsx` - Navigation layout
- `/src/frontend/src/lib/utils.ts` - Utility functions
- `/src/frontend/src/api/client.ts` - Axios HTTP client

#### shadcn/ui Components (10 components)
- `/src/frontend/src/components/ui/button.tsx`
- `/src/frontend/src/components/ui/card.tsx`
- `/src/frontend/src/components/ui/dialog.tsx`
- `/src/frontend/src/components/ui/input.tsx`
- `/src/frontend/src/components/ui/label.tsx`
- `/src/frontend/src/components/ui/table.tsx`
- `/src/frontend/src/components/ui/select.tsx`
- `/src/frontend/src/components/ui/accordion.tsx`
- `/src/frontend/src/components/ui/alert-dialog.tsx`
- `/src/frontend/src/components/ui/badge.tsx`

#### Pages (All in `/src/frontend/src/pages/`)
1. **ModelsPage.tsx** - Model management with card grid
   - Add/Edit model dialog with form validation
   - Test connection button
   - Enable/disable toggle
   - Delete with confirmation

2. **EndpointsPage.tsx** - API endpoint documentation
   - Three protocol cards (OpenAI, Anthropic, Gemini)
   - One-click copy Base URLs
   - Code examples in cURL, Python, Node.js
   - Accordion for integration guides

3. **LogsPage.tsx** - Request monitoring
   - Statistics cards (requests, tokens, latency, errors)
   - Filterable table (model, date range)
   - Pagination controls
   - Status badges

4. **SettingsPage.tsx** - System configuration
   - LiteLLM status card with running/stopped badge
   - Import presets button
   - Reset system with AlertDialog confirmation
   - Configuration display

#### Documentation
- `/docs/frontend-README.md` - Complete frontend documentation

## Installation & Setup

### 1. Install Bun (if not already installed)

```bash
curl -fsSL https://bun.sh/install | bash
```

### 2. Install Dependencies

```bash
cd /Users/quxiaopang/个人文件/代码/多端转发/src/frontend
bun install
```

### 3. Start Development Server

```bash
bun run dev
```

The app will start at `http://localhost:3000`

### 4. Build for Production

```bash
bun run build
bun run preview
```

## Features Overview

### Navigation
- Persistent top navigation bar
- Active route highlighting
- Icon + text labels for clarity

### Models Page
- 2-column card grid layout
- Each card shows:
  - Model name and provider
  - Enabled/Disabled badge
  - Masked API key
  - Base URL (if configured)
  - Created date
- Actions: Test, Edit, Delete
- Add button opens dialog form
- Form fields:
  - Model name (text input)
  - Provider (dropdown: OpenAI, Anthropic, Gemini, Azure, Other)
  - API Key (password input)
  - Base URL (optional)
  - Enabled checkbox

### Endpoints Page
- Protocol cards with colored indicators
- Base URL display with copy button
- Expandable integration guides:
  - cURL examples
  - Python SDK code
  - Node.js SDK code
- Copy button for each code block
- Documentation link

### Logs Page
- Top statistics row (4 cards):
  - Today's requests count
  - Total token usage
  - Average latency
  - Error rate percentage
- Filters:
  - Model selector dropdown
  - Date range selector
- Table columns:
  - Timestamp (formatted)
  - Model (badge)
  - Endpoint (monospace)
  - Status (colored badge)
  - Latency (formatted ms/s)
  - Tokens (input/output breakdown)
- Pagination with Previous/Next

### Settings Page
- Service status card:
  - Running/Stopped badge
  - Version number
  - Base URL
  - Health check endpoint
  - Refresh button
- Presets card:
  - Description of included models
  - Import button
- Danger zone (red border):
  - Reset system button
  - AlertDialog with "Are you sure?" confirmation
- Configuration display:
  - Timeout, retries, retention
  - Feature toggles (CORS, rate limiting)

## API Proxy Configuration

Vite automatically proxies `/api/*` to `http://localhost:8000`:

```typescript
// vite.config.ts
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true,
    },
  },
}
```

Frontend makes requests to `/api/models`, which proxies to `http://localhost:8000/api/models`.

## Tech Stack Details

- **Bun**: Fast JavaScript runtime and package manager
- **React 18**: Latest React with hooks
- **TypeScript**: Full type safety
- **Vite**: Lightning-fast HMR and builds
- **Tailwind CSS**: Utility-first styling
- **shadcn/ui**: High-quality Radix UI components
- **Lucide React**: Beautiful icon library
- **Axios**: HTTP client with interceptors
- **React Router v6**: Client-side routing

## Customization

### Colors
Edit `/src/frontend/src/index.css` for theme colors:
- Primary, secondary, destructive colors
- Dark mode support built-in

### Components
All shadcn/ui components are in `/src/frontend/src/components/ui/`
- Fully customizable
- Accessible by default (Radix UI)

### API Endpoints
Modify `/src/frontend/src/api/client.ts` to:
- Change base URL
- Add authentication headers
- Modify request/response interceptors

## Next Steps

1. Install dependencies: `bun install`
2. Start dev server: `bun run dev`
3. Open `http://localhost:3000`
4. Test all four pages
5. Connect to your backend API
6. Customize theme colors if needed

## File Paths Summary

All files are under `/Users/quxiaopang/个人文件/代码/多端转发/src/frontend/`

**Key Pages:**
- `/src/pages/ModelsPage.tsx`
- `/src/pages/EndpointsPage.tsx`
- `/src/pages/LogsPage.tsx`
- `/src/pages/SettingsPage.tsx`

**Main Config:**
- `package.json` - Bun dependencies
- `vite.config.ts` - Proxy to localhost:8000
- `src/App.tsx` - Routes
- `src/components/Layout.tsx` - Navigation

**API Client:**
- `src/api/client.ts` - Axios instance + API functions

All shadcn/ui components are in `src/components/ui/` directory.
