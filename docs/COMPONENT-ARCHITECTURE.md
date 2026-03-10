# LiteLLM Admin - Component Architecture

## Application Structure

```
App.tsx (BrowserRouter)
│
└── Layout.tsx (Navigation + Container)
    │
    ├── Header
    │   ├── Logo (Database icon + "LiteLLM Admin")
    │   └── Navigation
    │       ├── Link: Models (Database icon)
    │       ├── Link: Endpoints (Link icon)
    │       ├── Link: Logs (FileText icon)
    │       └── Link: Settings (Settings icon)
    │
    └── Routes
        │
        ├── /models → ModelsPage.tsx
        │   ├── Header (title + "Add Model" button)
        │   ├── Model Cards Grid (2 columns)
        │   │   └── Card (per model)
        │   │       ├── CardHeader
        │   │       │   ├── Title + Badge (Enabled/Disabled)
        │   │       │   └── Description (provider)
        │   │       ├── CardContent
        │   │       │   ├── API Key (masked)
        │   │       │   ├── Base URL
        │   │       │   └── Created date
        │   │       └── CardFooter
        │   │           ├── Button: Test (TestTube icon)
        │   │           ├── Button: Edit (Pencil icon)
        │   │           └── Button: Delete (Trash2 icon)
        │   │
        │   └── Dialog (Add/Edit Model)
        │       ├── DialogHeader (title + description)
        │       ├── DialogContent
        │       │   ├── Input: Model Name
        │       │   ├── Select: Provider
        │       │   ├── Input: API Key (password)
        │       │   ├── Input: Base URL
        │       │   └── Checkbox: Enabled
        │       └── DialogFooter
        │           ├── Button: Cancel
        │           └── Button: Save
        │
        ├── /endpoints → EndpointsPage.tsx
        │   ├── Header (title + description)
        │   └── Protocol Cards (3 cards)
        │       └── Card (per protocol)
        │           ├── CardHeader
        │           │   ├── Color dot + Title + "Active" badge
        │           │   └── Description
        │           ├── CardContent
        │           │   ├── Base URL box (with Copy button)
        │           │   └── Accordion (Integration guides)
        │           │       ├── AccordionItem: cURL
        │           │       │   └── Code block + Copy button
        │           │       ├── AccordionItem: Python
        │           │       │   └── Code block + Copy button
        │           │       └── AccordionItem: Node.js
        │           │           └── Code block + Copy button
        │           └── CardFooter
        │               └── "View Documentation" link
        │
        ├── /logs → LogsPage.tsx
        │   ├── Header (title + description)
        │   ├── Statistics Grid (4 cards)
        │   │   ├── Card: Today's Requests (Activity icon)
        │   │   ├── Card: Token Usage (Zap icon)
        │   │   ├── Card: Avg Latency (Calendar icon)
        │   │   └── Card: Error Rate (AlertCircle icon)
        │   │
        │   └── Logs Card
        │       ├── CardHeader
        │       │   ├── Title + Description
        │       │   └── Filters
        │       │       ├── Select: Model filter
        │       │       └── Select: Date range
        │       ├── CardContent
        │       │   ├── Table
        │       │   │   ├── TableHeader (6 columns)
        │       │   │   └── TableBody
        │       │   │       └── TableRow (per log)
        │       │   │           ├── Cell: Timestamp
        │       │   │           ├── Cell: Model (Badge)
        │       │   │           ├── Cell: Endpoint
        │       │   │           ├── Cell: Status (Badge)
        │       │   │           ├── Cell: Latency
        │       │   │           └── Cell: Tokens (in/out)
        │       │   │
        │       │   └── Pagination
        │       │       ├── Results count
        │       │       └── Buttons
        │       │           ├── Previous (ChevronLeft icon)
        │       │           ├── Page indicator
        │       │           └── Next (ChevronRight icon)
        │
        └── /settings → SettingsPage.tsx
            ├── Header (title + description)
            └── Settings Cards
                ├── Card: LiteLLM Service
                │   ├── CardHeader
                │   │   ├── Server icon + Title
                │   │   └── Badge (Running/Stopped)
                │   └── CardContent
                │       ├── Service status grid (2x2)
                │       │   ├── Status
                │       │   ├── Version
                │       │   ├── Base URL
                │       │   └── Health check
                │       └── Button: Refresh Status
                │
                ├── Card: Model Presets
                │   ├── CardHeader (Download icon + title)
                │   └── CardContent
                │       ├── Description
                │       ├── Preset list (muted box)
                │       └── Button: Import Preset Aliases
                │
                ├── Card: Danger Zone (red border)
                │   ├── CardHeader (AlertTriangle icon + title)
                │   └── CardContent
                │       ├── Reset description
                │       └── AlertDialog
                │           ├── AlertDialogTrigger (Button: Reset)
                │           └── AlertDialogContent
                │               ├── AlertDialogHeader
                │               │   ├── Title: "Are you absolutely sure?"
                │               │   └── Description: Warning text
                │               └── AlertDialogFooter
                │                   ├── AlertDialogCancel
                │                   └── AlertDialogAction: Reset
                │
                └── Card: Configuration
                    ├── CardHeader (title + description)
                    └── CardContent
                        └── Configuration list (5 items)
                            ├── Request Timeout
                            ├── Max Retries
                            ├── Log Retention
                            ├── Rate Limiting (Badge)
                            └── CORS (Badge)
```

## Component Dependencies

### shadcn/ui Components Used

1. **Button** (button.tsx)
   - Variants: default, outline, destructive, ghost, link
   - Sizes: default, sm, lg, icon
   - Used in: All pages for actions

2. **Card** (card.tsx)
   - Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter
   - Used in: All pages for content containers

3. **Dialog** (dialog.tsx)
   - Dialog, DialogTrigger, DialogContent, DialogHeader, DialogTitle, DialogDescription, DialogFooter
   - Used in: ModelsPage for Add/Edit forms

4. **Table** (table.tsx)
   - Table, TableHeader, TableBody, TableRow, TableHead, TableCell
   - Used in: LogsPage for log entries

5. **Select** (select.tsx)
   - Select, SelectTrigger, SelectValue, SelectContent, SelectItem
   - Used in: ModelsPage (provider), LogsPage (filters)

6. **Accordion** (accordion.tsx)
   - Accordion, AccordionItem, AccordionTrigger, AccordionContent
   - Used in: EndpointsPage for code examples

7. **AlertDialog** (alert-dialog.tsx)
   - AlertDialog, AlertDialogTrigger, AlertDialogContent, AlertDialogHeader, AlertDialogTitle, AlertDialogDescription, AlertDialogFooter, AlertDialogAction, AlertDialogCancel
   - Used in: SettingsPage for reset confirmation

8. **Badge** (badge.tsx)
   - Variants: default, secondary, destructive, outline, success, warning
   - Used in: All pages for status indicators

9. **Input** (input.tsx)
   - Standard text/password input
   - Used in: ModelsPage dialog forms

10. **Label** (label.tsx)
    - Form labels
    - Used in: ModelsPage dialog forms

### External Libraries

- **Lucide React**: Icons throughout the app
  - Database, Link, FileText, Settings (navigation)
  - Plus, TestTube, Pencil, Trash2, Power (actions)
  - Copy, Check, ExternalLink (utilities)
  - Activity, Zap, Calendar, AlertCircle (metrics)
  - ChevronLeft, ChevronRight, ChevronDown, ChevronUp (navigation)
  - Server, Download, RefreshCw, AlertTriangle (settings)

- **Axios**: HTTP client in api/client.ts
  - Request/response interceptors
  - Error handling

- **React Router**: Navigation
  - BrowserRouter, Routes, Route, Navigate, Link, useLocation

## State Management

### ModelsPage
- `models` - List of model configurations
- `loading` - Loading state
- `dialogOpen` - Add/Edit dialog visibility
- `editingModel` - Currently editing model (null for new)
- `formData` - Form field values

### EndpointsPage
- `copiedUrl` - ID of copied URL (for feedback)
- `copiedCode` - ID of copied code (for feedback)

### LogsPage
- `logs` - List of log entries
- `stats` - Statistics data
- `loading` - Loading state
- `filters` - Model and date range filters
- `page` - Current page number
- `total` - Total log count

### SettingsPage
- `status` - Service status data
- `loading` - Loading state

## API Functions (client.ts)

### Models
- `modelsAPI.list()` - GET /api/models
- `modelsAPI.create(data)` - POST /api/models
- `modelsAPI.update(id, data)` - PUT /api/models/:id
- `modelsAPI.delete(id)` - DELETE /api/models/:id
- `modelsAPI.test(id)` - POST /api/models/:id/test

### Logs
- `logsAPI.list(params)` - GET /api/logs?model=&page=&limit=
- `logsAPI.stats()` - GET /api/logs/stats

### Settings
- `settingsAPI.getStatus()` - GET /api/status
- `settingsAPI.importPresets()` - POST /api/settings/import-presets
- `settingsAPI.reset()` - POST /api/settings/reset

## Styling Approach

- **Tailwind CSS** for all styling
- **CSS Variables** for theme colors (light/dark mode ready)
- **shadcn/ui** design system for consistency
- **Responsive** grid layouts (md: breakpoints)
- **Semantic colors**:
  - Primary: Blue (links, buttons)
  - Success: Green (enabled, success)
  - Warning: Yellow (warnings)
  - Destructive: Red (errors, delete)
  - Muted: Gray (secondary text)

## User Interactions

### Copy to Clipboard
- Base URLs in EndpointsPage
- Code examples in EndpointsPage
- Shows Check icon for 2 seconds on success

### Form Validation
- Required fields in model form
- Password input for API keys
- Checkbox for enable/disable

### Confirmations
- Delete model: browser confirm()
- Reset system: AlertDialog with explicit action

### Loading States
- Skeleton/loading text while fetching data
- Disabled buttons during operations

### Error Handling
- Alert() for errors (can be replaced with toast)
- Console.error() for debugging

## Responsive Design

- **Mobile**: Single column layout
- **Tablet (md)**: 2-column grid for cards
- **Desktop**: Full navigation, optimal spacing

All components are mobile-friendly with proper touch targets.
