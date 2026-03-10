import { useState } from 'react';
import { Copy, Check, ExternalLink } from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from '@/components/ui/accordion';

const endpoints = [
  {
    id: 'openai',
    name: 'OpenAI 兼容',
    description: 'Compatible with OpenAI SDK and API',
    baseUrl: 'http://localhost:8000/v1',
    color: 'bg-green-500',
    integration: {
      curl: `curl http://localhost:8000/v1/chat/completions \\
  -H "Content-Type: application/json" \\
  -H "Authorization: Bearer YOUR_API_KEY" \\
  -d '{
    "model": "gpt-4-turbo",
    "messages": [{"role": "user", "content": "Hello!"}]
  }'`,
      python: `from openai import OpenAI

client = OpenAI(
    api_key="YOUR_API_KEY",
    base_url="http://localhost:8000/v1"
)

response = client.chat.completions.create(
    model="gpt-4-turbo",
    messages=[{"role": "user", "content": "Hello!"}]
)

print(response.choices[0].message.content)`,
      nodejs: `import OpenAI from 'openai';

const client = new OpenAI({
  apiKey: 'YOUR_API_KEY',
  baseURL: 'http://localhost:8000/v1'
});

const response = await client.chat.completions.create({
  model: 'gpt-4-turbo',
  messages: [{ role: 'user', content: 'Hello!' }]
});

console.log(response.choices[0].message.content);`,
    },
  },
  {
    id: 'anthropic',
    name: 'Anthropic 兼容',
    description: 'Compatible with Claude SDK',
    baseUrl: 'http://localhost:8000/anthropic',
    color: 'bg-orange-500',
    integration: {
      curl: `curl http://localhost:8000/anthropic/v1/messages \\
  -H "Content-Type: application/json" \\
  -H "X-API-Key: YOUR_API_KEY" \\
  -H "anthropic-version: 2023-06-01" \\
  -d '{
    "model": "claude-3-opus-20240229",
    "max_tokens": 1024,
    "messages": [{"role": "user", "content": "Hello!"}]
  }'`,
      python: `from anthropic import Anthropic

client = Anthropic(
    api_key="YOUR_API_KEY",
    base_url="http://localhost:8000/anthropic"
)

message = client.messages.create(
    model="claude-3-opus-20240229",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Hello!"}]
)

print(message.content[0].text)`,
      nodejs: `import Anthropic from '@anthropic-ai/sdk';

const client = new Anthropic({
  apiKey: 'YOUR_API_KEY',
  baseURL: 'http://localhost:8000/anthropic'
});

const message = await client.messages.create({
  model: 'claude-3-opus-20240229',
  max_tokens: 1024,
  messages: [{ role: 'user', content: 'Hello!' }]
});

console.log(message.content[0].text);`,
    },
  },
  {
    id: 'gemini',
    name: 'Google Gemini',
    description: 'Compatible with Google Generative AI',
    baseUrl: 'http://localhost:8000/gemini',
    color: 'bg-blue-500',
    integration: {
      curl: `curl http://localhost:8000/gemini/v1/models/gemini-pro:generateContent \\
  -H "Content-Type: application/json" \\
  -d '{
    "contents": [{"parts": [{"text": "Hello!"}]}]
  }'`,
      python: `import requests

response = requests.post(
    "http://localhost:8000/gemini/v1/models/gemini-pro:generateContent",
    json={
        "contents": [{"parts": [{"text": "Hello!"}]}]
    }
)

print(response.json()['candidates'][0]['content']['parts'][0]['text'])`,
      nodejs: `const response = await fetch(
  'http://localhost:8000/gemini/v1/models/gemini-pro:generateContent',
  {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      contents: [{ parts: [{ text: 'Hello!' }] }]
    })
  }
);

const data = await response.json();
console.log(data.candidates[0].content.parts[0].text);`,
    },
  },
];

export default function EndpointsPage() {
  const [copiedUrl, setCopiedUrl] = useState<string | null>(null);
  const [copiedCode, setCopiedCode] = useState<string | null>(null);

  const copyToClipboard = async (text: string, id: string, type: 'url' | 'code') => {
    try {
      await navigator.clipboard.writeText(text);
      if (type === 'url') {
        setCopiedUrl(id);
        setTimeout(() => setCopiedUrl(null), 2000);
      } else {
        setCopiedCode(id);
        setTimeout(() => setCopiedCode(null), 2000);
      }
    } catch (error) {
      console.error('Failed to copy:', error);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">API 接入点</h2>
        <p className="text-muted-foreground">Access your models through multiple protocol interfaces</p>
      </div>

      <div className="grid gap-6">
        {endpoints.map((endpoint) => (
          <Card key={endpoint.id}>
            <CardHeader>
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  <div className={`w-3 h-3 rounded-full ${endpoint.color}`} />
                  <CardTitle>{endpoint.name}</CardTitle>
                </div>
                <Badge variant="outline">Active</Badge>
              </div>
              <CardDescription>{endpoint.description}</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between p-3 bg-muted rounded-md">
                <code className="text-sm font-mono">{endpoint.baseUrl}</code>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => copyToClipboard(endpoint.baseUrl, endpoint.id, 'url')}
                >
                  {copiedUrl === endpoint.id ? (
                    <Check className="h-4 w-4 text-green-500" />
                  ) : (
                    <Copy className="h-4 w-4" />
                  )}
                </Button>
              </div>

              <Accordion type="single" collapsible className="w-full">
                <AccordionItem value="curl">
                  <AccordionTrigger>cURL Example</AccordionTrigger>
                  <AccordionContent>
                    <div className="relative">
                      <pre className="p-4 bg-muted rounded-md overflow-x-auto text-xs">
                        <code>{endpoint.integration.curl}</code>
                      </pre>
                      <Button
                        variant="ghost"
                        size="sm"
                        className="absolute top-2 right-2"
                        onClick={() =>
                          copyToClipboard(
                            endpoint.integration.curl,
                            `${endpoint.id}-curl`,
                            'code'
                          )
                        }
                      >
                        {copiedCode === `${endpoint.id}-curl` ? (
                          <Check className="h-4 w-4 text-green-500" />
                        ) : (
                          <Copy className="h-4 w-4" />
                        )}
                      </Button>
                    </div>
                  </AccordionContent>
                </AccordionItem>

                <AccordionItem value="python">
                  <AccordionTrigger>Python Example</AccordionTrigger>
                  <AccordionContent>
                    <div className="relative">
                      <pre className="p-4 bg-muted rounded-md overflow-x-auto text-xs">
                        <code>{endpoint.integration.python}</code>
                      </pre>
                      <Button
                        variant="ghost"
                        size="sm"
                        className="absolute top-2 right-2"
                        onClick={() =>
                          copyToClipboard(
                            endpoint.integration.python,
                            `${endpoint.id}-python`,
                            'code'
                          )
                        }
                      >
                        {copiedCode === `${endpoint.id}-python` ? (
                          <Check className="h-4 w-4 text-green-500" />
                        ) : (
                          <Copy className="h-4 w-4" />
                        )}
                      </Button>
                    </div>
                  </AccordionContent>
                </AccordionItem>

                <AccordionItem value="nodejs">
                  <AccordionTrigger>Node.js Example</AccordionTrigger>
                  <AccordionContent>
                    <div className="relative">
                      <pre className="p-4 bg-muted rounded-md overflow-x-auto text-xs">
                        <code>{endpoint.integration.nodejs}</code>
                      </pre>
                      <Button
                        variant="ghost"
                        size="sm"
                        className="absolute top-2 right-2"
                        onClick={() =>
                          copyToClipboard(
                            endpoint.integration.nodejs,
                            `${endpoint.id}-nodejs`,
                            'code'
                          )
                        }
                      >
                        {copiedCode === `${endpoint.id}-nodejs` ? (
                          <Check className="h-4 w-4 text-green-500" />
                        ) : (
                          <Copy className="h-4 w-4" />
                        )}
                      </Button>
                    </div>
                  </AccordionContent>
                </AccordionItem>
              </Accordion>

              <div className="flex items-center justify-between pt-2 border-t">
                <span className="text-sm text-muted-foreground">Need help with integration?</span>
                <Button variant="link" size="sm">
                  View Documentation
                  <ExternalLink className="ml-2 h-4 w-4" />
                </Button>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
