'use client';

import { useState, useEffect, useRef } from 'react';
import { productAPI } from '@/lib/api';

// Simple markdown renderer for basic formatting
function renderMarkdown(text: string): JSX.Element {
  // Split by paragraphs (double newlines)
  const paragraphs = text.split(/\n\n+/);
  
  return (
    <>
      {paragraphs.map((paragraph, pIndex) => {
        const parts: (string | JSX.Element)[] = [];
        let currentIndex = 0;
        let key = 0;

        // Match **bold** text
        const boldRegex = /\*\*(.*?)\*\*/g;
        let match;

        while ((match = boldRegex.exec(paragraph)) !== null) {
          // Add text before the match
          if (match.index > currentIndex) {
            parts.push(paragraph.substring(currentIndex, match.index));
          }
          
          // Add the bold text
          parts.push(
            <strong key={key++} className="font-semibold text-gray-900">
              {match[1]}
            </strong>
          );
          
          currentIndex = match.index + match[0].length;
        }

        // Add remaining text
        if (currentIndex < paragraph.length) {
          parts.push(paragraph.substring(currentIndex));
        }

        // If no markdown was found, use original paragraph
        const content = parts.length > 0 ? parts : [paragraph];

        return (
          <p key={pIndex} className={pIndex > 0 ? 'mt-3' : ''}>
            {content}
          </p>
        );
      })}
    </>
  );
}

interface Product {
  title: string;
  price: number | string;
  source: string;
  rating?: number;
  reviews?: number;
  availability?: string;
  product_link: string;
  thumbnail?: string;
}

interface AIInsightProps {
  query: string;
  products: Product[];
}

export default function AIInsight({ query, products }: AIInsightProps) {
  const [insight, setInsight] = useState<string>('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string>('');
  const previousProductsRef = useRef<string>('');

  useEffect(() => {
    // Create a unique key from products to detect new searches
    // Only fetch when products actually change (new search results)
    const productsKey = JSON.stringify(
      products.map(p => ({ title: p.title, source: p.source, price: p.price }))
    );

    // Skip if products haven't changed (same search results)
    if (productsKey === previousProductsRef.current) {
      return;
    }

    // Update the ref to track current products
    previousProductsRef.current = productsKey;

    const fetchInsights = async () => {
      if (!products || products.length === 0) {
        setLoading(false);
        setInsight('');
        return;
      }

      setLoading(true);
      setError('');
      setInsight(''); // Clear previous insight
      
      try {
        const response = await productAPI.getAIInsights(query, products);
        if (response.success) {
          setInsight(response.insight);
        } else {
          setError(response.error || 'Failed to generate insights');
        }
      } catch (err: any) {
        setError(err.message || 'Failed to load AI insights');
      } finally {
        setLoading(false);
      }
    };

    fetchInsights();
  }, [products, query]); // Keep query in deps but only trigger on products change

  if (loading) {
    return (
      <div className="bg-gradient-to-r from-purple-50 to-blue-50 border border-purple-200 rounded-xl p-6 mb-6 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="flex-shrink-0">
            <div className="w-10 h-10 bg-gradient-to-br from-purple-500 to-blue-500 rounded-lg flex items-center justify-center">
              <svg className="w-6 h-6 text-white animate-pulse" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
              </svg>
            </div>
          </div>
          <div className="flex-1">
            <div className="h-4 bg-purple-200 rounded w-3/4 mb-2 animate-pulse"></div>
            <div className="h-4 bg-purple-200 rounded w-1/2 animate-pulse"></div>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return null; // Silently fail - don't show error to user
  }

  if (!insight) {
    return null;
  }

  return (
    <div className="bg-gradient-to-r from-purple-50 via-blue-50 to-indigo-50 border border-purple-200 rounded-xl p-6 mb-6 shadow-sm hover:shadow-md transition-shadow">
      <div className="flex items-start gap-4">
        <div className="flex-shrink-0">
          <div className="w-12 h-12 bg-gradient-to-br from-purple-500 to-blue-500 rounded-xl flex items-center justify-center shadow-lg">
            <svg className="w-7 h-7 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
            </svg>
          </div>
        </div>
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-2">
            <h3 className="text-lg font-bold bg-gradient-to-r from-purple-600 to-blue-600 bg-clip-text text-transparent">
              AI Shopping Insight
            </h3>
            <span className="px-2 py-1 text-xs font-semibold text-purple-700 bg-purple-100 rounded-full">
              Powered by Gemini
            </span>
          </div>
          <div className="text-gray-700 leading-relaxed">
            {renderMarkdown(insight)}
          </div>
        </div>
      </div>
    </div>
  );
}

