'use client';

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

interface ProductCardProps {
  product: Product;
  isLowest?: boolean;
}

export default function ProductCard({ product, isLowest = false }: ProductCardProps) {
  const price = parseFloat(String(product.price)) || 0;
  const rating = product.rating || 0;
  const reviews = product.reviews || 0;

  return (
    <div
      className={`bg-white rounded-lg shadow-lg overflow-hidden border-2 ${
        isLowest ? 'border-green-500' : 'border-gray-200'
      }`}
    >
      <div className="relative">
        {isLowest && (
          <div className="absolute top-2 right-2 bg-green-500 text-white px-3 py-1 rounded-full text-sm font-semibold z-10">
            Best Price
          </div>
        )}
        {product.thumbnail ? (
          <img
            src={product.thumbnail}
            alt={product.title}
            className="w-full h-48 object-cover"
            onError={(e) => {
              (e.target as HTMLImageElement).src =
                'https://via.placeholder.com/300x200?text=No+Image';
            }}
          />
        ) : (
          <div className="w-full h-48 bg-gray-200 flex items-center justify-center">
            <span className="text-gray-400">No Image</span>
          </div>
        )}
      </div>
      <div className="p-6">
        <div className="mb-4">
          <h3 className="text-lg font-semibold text-gray-800 mb-2 line-clamp-2">
            {product.title}
          </h3>
          <div className="flex items-center justify-between mb-2">
            <span
              className={`text-2xl font-bold ${
                isLowest ? 'text-green-600' : 'text-gray-800'
              }`}
            >
              ₹{price.toLocaleString('en-IN')}
            </span>
            <span className="text-sm text-gray-500">{product.source}</span>
          </div>
        </div>

        <div className="space-y-2 mb-4">
          {rating > 0 ? (
            <div className="flex items-center">
              <span className="text-yellow-500 mr-2">★</span>
              <span className="text-sm text-gray-700">
                {rating.toFixed(1)} ({reviews.toLocaleString()} reviews)
              </span>
            </div>
          ) : (
            <span className="text-sm text-gray-500">No ratings</span>
          )}

          <div className="text-sm text-gray-600">
            <span className="font-medium">Availability:</span>{' '}
            {product.availability || 'Not specified'}
          </div>
        </div>

        <a
          href={product.product_link}
          target="_blank"
          rel="noopener noreferrer"
          className="block w-full bg-blue-600 hover:bg-blue-700 text-white text-center py-2 px-4 rounded-lg transition-colors"
        >
          View on {product.source}
        </a>
      </div>
    </div>
  );
}

