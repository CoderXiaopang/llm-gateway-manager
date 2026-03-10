import { Link, useLocation } from 'react-router-dom';
import { Database, Link as LinkIcon, FileText, Settings } from 'lucide-react';
import { cn } from '@/lib/utils';

const navigation = [
  { name: '模型管理', href: '/models', icon: Database },
  { name: '接入总览', href: '/endpoints', icon: LinkIcon },
  { name: '请求日志', href: '/logs', icon: FileText },
  { name: '系统设置', href: '/settings', icon: Settings },
];

export function Layout({ children }: { children: React.ReactNode }) {
  const location = useLocation();

  return (
    <div className="min-h-screen bg-background">
      <div className="border-b">
        <div className="flex h-16 items-center px-6">
          <div className="flex items-center space-x-2">
            <Database className="h-6 w-6 text-primary" />
            <h1 className="text-xl font-bold">LiteLLM 管理后台</h1>
          </div>
          <nav className="ml-12 flex items-center space-x-6">
            {navigation.map((item) => {
              const Icon = item.icon;
              const isActive = location.pathname === item.href;
              return (
                <Link
                  key={item.name}
                  to={item.href}
                  className={cn(
                    'flex items-center space-x-2 text-sm font-medium transition-colors hover:text-primary',
                    isActive ? 'text-primary' : 'text-muted-foreground'
                  )}
                >
                  <Icon className="h-4 w-4" />
                  <span>{item.name}</span>
                </Link>
              );
            })}
          </nav>
        </div>
      </div>
      <main className="container mx-auto py-6 px-6">{children}</main>
    </div>
  );
}
