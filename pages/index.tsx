"use client"

import { useEffect, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import remarkBreaks from 'remark-breaks';

export default function Home() {
    const [idea, setIdea] = useState<string>('…loading');
    const [isStreaming, setIsStreaming] = useState(true);

    useEffect(() => {
        const controller = new AbortController();
        let buffer = '';

        const readIdea = async () => {
            try {
                const response = await fetch('/api', { signal: controller.signal });
                if (!response.ok) {
                    const errorBody = await response.text();
                    const message = `API request failed (${response.status}): ${errorBody}`;
                    console.error(message);
                    setIdea(message);
                    return;
                }
                if (!response.body) {
                    throw new Error('Streaming response body is unavailable');
                }

                const reader = response.body.getReader();
                const decoder = new TextDecoder();
                while (true) {
                    const { done, value } = await reader.read();
                    if (done) break;
                    buffer += decoder.decode(value, { stream: true });
                    setIdea(buffer);
                }
                buffer += decoder.decode();
                setIdea(buffer);
            } catch (error) {
                if (controller.signal.aborted) return;
                console.error('Error fetching idea:', error);
                setIdea(
                    buffer || `Error fetching idea: ${error instanceof Error ? error.message : String(error)}`
                );
            } finally {
                if (!controller.signal.aborted) {
                    setIsStreaming(false);
                }
            }
        };

        void readIdea();
        return () => controller.abort();
    }, []);

    return (
        <main className="p-8 font-sans">
            <h1 className="text-3xl font-bold mb-4">
                Business Idea Generator
            </h1>
            <div className="w-full max-w-2xl p-6 bg-white dark:bg-gray-800 border border-gray-300 dark:border-gray-600 rounded-lg shadow-md">
                <div className="prose prose-gray dark:prose-invert max-w-none">
                    {isStreaming ? (
                        <p className="whitespace-pre-wrap">{idea}</p>
                    ) : (
                        <ReactMarkdown
                            remarkPlugins={[remarkGfm, remarkBreaks]}
                        >
                            {idea}
                        </ReactMarkdown>
                    )}
                </div>
            </div>
        </main>
    );
}