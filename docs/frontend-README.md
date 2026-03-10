# LiteLLM Admin Frontend

A modern React-based admin interface for managing LiteLLM proxy configurations.

## Tech Stack

- **Runtime**: Bun
- **Framework**: React 18 + TypeScript
- **Build Tool**: Vite
- **UI Components**: shadcn/ui + Tailwind CSS
- **Routing**: React Router v6
- **HTTP Client**: Axios
- **Charts**: Recharts
- **Icons**: Lucide React

## Features

### 1. Models Management (`/models`)
- View all configured AI models in a card grid layout
- Add/Edit models with Dialog forms
- Test model connectivity
- Enable/disable models
- Delete model configurations

### 2. API Endpoints (`/endpoints`)
- Three protocol cards: OpenAI, Anthropic, Gemini
- One-click copy Base URLs
- Integration guides with code examples (cURL, Python, Node.js)
- Expandable accordion for each protocol

### 3. Request Logs (`/logs`)
- Statistics cards: Requests, Tokens, Latency, Error Rate
- Filterable log table (by model, date range)
- Pagination support
- Status badges and metrics

### 4. System Settings (`/settings`)
- LiteLLM service status with Badge indicators
- Import preset model aliases
- System reset with confirmation dialog
- Configuration display

## Installation

Install dependencies using Bun:

```bash
cd src/frontend
bun install
```

## Development

Start the development server:

```bash
bun run dev
```

The app will be available at `http://localhost:3000`

API requests are proxied to `http://localhost:8000` via Vite configuration.

## Build

Create a production build:

```bash
bun run build
```

Preview the production build:

```bash
bun run preview
```

## Project Structure

```
src/
├── api/
│   └── client.ts          # Axios client & API functions
├── components/
│   ├── Layout.tsx         # Main layout with navigation
│   └── ui/               # shadcn/ui components
│       ├── button.tsx
│       ├── card.tsx
│       ├── dialog.tsx
│       ├── table.tsx
│       ├── select.tsx
│       ├── accordion.tsx
│       ├── alert-dialog.tsx
│       └── badge.tsx
├── pages/
│   ├── ModelsPage.tsx    # Model management
│   ├── EndpointsPage.tsx # API endpoints
│   ├── LogsPage.tsx      # Request logs
│   └── SettingsPage.tsx  # System settings
├── lib/
│   └── utils.ts          # Utility functions
├── App.tsx               # Route configuration
├── main.tsx              # Application entry
└── index.css             # Tailwind styles
```

## API Integration

The frontend expects the following backend endpoints:

- `GET /api/models` - List models
- `POST /api/models` - Create model
- `PUT /api/models/:id` - Update model
- `DELETE /api/models/:id` - Delete model
- `POST /api/models/:id/test` - Test model connection
- `GET /api/logs` - List logs with pagination
- `GET /api/logs/stats` - Get statistics
- `GET /api/status` - Get service status
- `POST /api/settings/import-presets` - Import presets
- `POST /api/settings/reset` - Reset system

## Configuration

### Vite Proxy

API requests are proxied in `vite.config.ts`:

```typescript
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true,
    },
  },
}
```

### Tailwind Theme

Customize theme colors in `tailwind.config.js` and `src/index.css`.

## License

MIT
