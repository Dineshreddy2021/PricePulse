'use client';

import ProductCard from './ProductCard';
import AIInsight from './AIInsight';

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

interface ProductComparisonProps {
  products: Product[];
  query: string;
}

export default function ProductComparison({ products, query }: ProductComparisonProps) {
  if (!products || products.length === 0) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500 text-lg">No products found for &quot;{query}&quot;</p>
        <p className="text-gray-400 text-sm mt-2">Try searching for a different product</p>
      </div>
    );
  }

  // Find the lowest price
  const prices = products
    .map((p) => parseFloat(String(p.price)) || 0)
    .filter((p) => p > 0);
  const lowestPrice = prices.length > 0 ? Math.min(...prices) : null;

  // Group products by platform dynamically
  const platformMap: { [key: string]: Product } = {};

  products.forEach((product) => {
    const platform = product.source;
    if (!platformMap[platform]) {
      platformMap[platform] = product;
    }
  });

  // Get all unique platforms
  const platforms = Object.keys(platformMap);

  // Determine grid columns based on number of platforms
  const getGridCols = () => {
    if (platforms.length === 1) return 'grid-cols-1';
    if (platforms.length === 2) return 'md:grid-cols-2';
    if (platforms.length <= 4) return 'md:grid-cols-2 lg:grid-cols-4';
    if (platforms.length <= 6) return 'md:grid-cols-2 lg:grid-cols-3';
    return 'md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4';
  };

  return (
    <div>
      <div className="mb-6">
        <h2 className="text-2xl font-bold text-gray-800 mb-2">Comparing: {query}</h2>
        <p className="text-gray-600">Found products from {platforms.length} platform(s)</p>
      </div>

      {/* AI Insight Box */}
      <AIInsight query={query} products={products} />

      <div className={`grid grid-cols-1 ${getGridCols()} gap-6`}>
        {platforms.map((platform) => {
          const product = platformMap[platform];
          const price = parseFloat(String(product.price)) || 0;
          const isLowest = lowestPrice !== null && price === lowestPrice;

          return (
            <ProductCard key={platform} product={product} isLowest={isLowest} />
          );
        })}
      </div>
    </div>
  );
}

