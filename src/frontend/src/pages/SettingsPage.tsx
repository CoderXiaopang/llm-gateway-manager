import { useState, useEffect } from 'react';
import { Settings as SettingsIcon, Download, RefreshCw, AlertTriangle, Server } from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from '@/components/ui/alert-dialog';
import { settingsAPI } from '@/api/client';

export default function SettingsPage() {
  const [status, setStatus] = useState<{ status: string; version: string } | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadStatus();
  }, []);

  const loadStatus = async () => {
    try {
      setLoading(true);
      const data = await settingsAPI.getStatus() as unknown as { status: string; version: string };
      setStatus(data);
    } catch (error) {
      console.error('Failed to load status:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleImportPresets = async () => {
    try {
      await settingsAPI.importPresets();
      alert('Preset model aliases imported successfully!');
    } catch (error) {
      alert('Failed to import presets: ' + (error as Error).message);
    }
  };

  const handleReset = async () => {
    try {
      await settingsAPI.reset();
      alert('System reset successfully!');
      window.location.reload();
    } catch (error) {
      alert('Failed to reset system: ' + (error as Error).message);
    }
  };

  if (loading) {
    return <div className="text-center py-12">Loading...</div>;
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Settings</h2>
        <p className="text-muted-foreground">Manage system configuration and preferences</p>
      </div>

      <div className="grid gap-6">
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-3">
                <Server className="h-5 w-5 text-primary" />
                <CardTitle>LiteLLM 服务</CardTitle>
              </div>
              <Badge variant={status?.status === 'running' ? 'success' : 'destructive'}>
                {status?.status === 'running' ? 'Running' : 'Stopped'}
              </Badge>
            </div>
            <CardDescription>Proxy service status and information</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-1">
                <p className="text-sm text-muted-foreground">Service Status</p>
                <p className="text-lg font-semibold capitalize">{status?.status || 'Unknown'}</p>
              </div>
              <div className="space-y-1">
                <p className="text-sm text-muted-foreground">Version</p>
                <p className="text-lg font-semibold">{status?.version || 'N/A'}</p>
              </div>
              <div className="space-y-1">
                <p className="text-sm text-muted-foreground">Base URL</p>
                <p className="text-sm font-mono">http://localhost:8000</p>
              </div>
              <div className="space-y-1">
                <p className="text-sm text-muted-foreground">Health Check</p>
                <p className="text-sm font-mono">/health</p>
              </div>
            </div>
            <div className="flex items-center justify-end">
              <Button variant="outline" size="sm" onClick={loadStatus}>
                <RefreshCw className="mr-2 h-4 w-4" />
                Refresh Status
              </Button>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <div className="flex items-center space-x-3">
              <Download className="h-5 w-5 text-primary" />
              <CardTitle>Model Presets</CardTitle>
            </div>
            <CardDescription>Import pre-configured model aliases</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="text-sm text-muted-foreground">
              Import a curated list of popular model aliases including GPT-4, Claude 3, Gemini, and more.
              This will add convenient shortcuts to commonly used models.
            </p>
            <div className="bg-muted p-4 rounded-md">
              <p className="text-sm font-medium mb-2">Included presets:</p>
              <ul className="text-sm text-muted-foreground space-y-1 list-disc list-inside">
                <li>gpt-4-turbo, gpt-4, gpt-3.5-turbo</li>
                <li>claude-3-opus, claude-3-sonnet, claude-3-haiku</li>
                <li>gemini-pro, gemini-pro-vision</li>
                <li>And more...</li>
              </ul>
            </div>
            <Button onClick={handleImportPresets}>
              <Download className="mr-2 h-4 w-4" />
              Import Preset Aliases
            </Button>
          </CardContent>
        </Card>

        <Card className="border-destructive">
          <CardHeader>
            <div className="flex items-center space-x-3">
              <AlertTriangle className="h-5 w-5 text-destructive" />
              <CardTitle className="text-destructive">Danger Zone</CardTitle>
            </div>
            <CardDescription>Irreversible and destructive actions</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <h4 className="font-medium">Reset System</h4>
              <p className="text-sm text-muted-foreground">
                This will delete all configured models, clear all logs, and reset the system to its default state.
                This action cannot be undone.
              </p>
            </div>
            <AlertDialog>
              <AlertDialogTrigger asChild>
                <Button variant="destructive">
                  <AlertTriangle className="mr-2 h-4 w-4" />
                  Reset System
                </Button>
              </AlertDialogTrigger>
              <AlertDialogContent>
                <AlertDialogHeader>
                  <AlertDialogTitle>Are you absolutely sure?</AlertDialogTitle>
                  <AlertDialogDescription>
                    This action cannot be undone. This will permanently delete all configured models,
                    clear all request logs, and reset all settings to their default values.
                  </AlertDialogDescription>
                </AlertDialogHeader>
                <AlertDialogFooter>
                  <AlertDialogCancel>Cancel</AlertDialogCancel>
                  <AlertDialogAction
                    onClick={handleReset}
                    className="bg-destructive text-destructive-foreground hover:bg-destructive/90"
                  >
                    Yes, reset everything
                  </AlertDialogAction>
                </AlertDialogFooter>
              </AlertDialogContent>
            </AlertDialog>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Configuration</CardTitle>
            <CardDescription>System configuration and environment variables</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              <div className="flex items-center justify-between py-2 border-b">
                <span className="text-sm font-medium">Request Timeout</span>
                <span className="text-sm text-muted-foreground">30s</span>
              </div>
              <div className="flex items-center justify-between py-2 border-b">
                <span className="text-sm font-medium">Max Retries</span>
                <span className="text-sm text-muted-foreground">3</span>
              </div>
              <div className="flex items-center justify-between py-2 border-b">
                <span className="text-sm font-medium">Log Retention</span>
                <span className="text-sm text-muted-foreground">30 days</span>
              </div>
              <div className="flex items-center justify-between py-2 border-b">
                <span className="text-sm font-medium">Rate Limiting</span>
                <Badge variant="success">Enabled</Badge>
              </div>
              <div className="flex items-center justify-between py-2">
                <span className="text-sm font-medium">CORS</span>
                <Badge variant="success">Enabled</Badge>
              </div>
            </div>
            <p className="text-xs text-muted-foreground mt-4">
              Advanced configuration options can be modified in the config.yaml file.
            </p>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
