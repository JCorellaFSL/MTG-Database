/**
 * CardImage Component
 * 
 * Displays MTG card images with loading states, fallbacks, and lazy loading.
 * Handles different image sizes and provides hover effects.
 */

import React, { useState, useEffect } from 'react';
import { Card } from '../../services';

interface CardImageProps {
  card: Card;
  size?: 'small' | 'normal' | 'large';
  className?: string;
  showHover?: boolean;
  lazy?: boolean;
  onClick?: () => void;
}

const CardImage: React.FC<CardImageProps> = ({
  card,
  size = 'normal',
  className = '',
  showHover = true,
  lazy = true,
  onClick
}) => {
  const [imageLoaded, setImageLoaded] = useState(false);
  const [imageError, setImageError] = useState(false);
  const [currentImageUrl, setCurrentImageUrl] = useState<string>('');

  // Get appropriate image URL based on size
  useEffect(() => {
    const imageUris = card.image_uris;
    if (!imageUris) {
      setImageError(true);
      return;
    }

    let imageUrl = '';
    switch (size) {
      case 'small':
        imageUrl = imageUris.small || imageUris.normal || imageUris.large || '';
        break;
      case 'large':
        imageUrl = imageUris.large || imageUris.normal || imageUris.small || '';
        break;
      case 'normal':
      default:
        imageUrl = imageUris.normal || imageUris.large || imageUris.small || '';
        break;
    }

    if (!imageUrl) {
      setImageError(true);
    } else {
      setCurrentImageUrl(imageUrl);
    }
  }, [card, size]);

  const handleImageLoad = () => {
    setImageLoaded(true);
    setImageError(false);
  };

  const handleImageError = () => {
    setImageError(true);
    setImageLoaded(false);
  };

  const handleClick = () => {
    if (onClick) {
      onClick();
    }
  };

  // Size classes
  const sizeClasses = {
    small: 'w-24 h-32',
    normal: 'w-48 h-64',
    large: 'w-64 h-80'
  };

  // Base classes
  const baseClasses = `
    ${sizeClasses[size]}
    rounded-lg
    border
    border-gray-300
    shadow-sm
    transition-all
    duration-200
    ${onClick ? 'cursor-pointer' : ''}
    ${showHover && onClick ? 'hover:shadow-lg hover:scale-105' : ''}
    ${className}
  `.trim();

  // Loading placeholder
  if (!currentImageUrl || (!imageLoaded && !imageError)) {
    return (
      <div className={`${baseClasses} bg-gray-200 flex items-center justify-center`}>
        <div className="text-center text-gray-500">
          {imageError ? (
            <>
              <div className="text-2xl mb-2">🃏</div>
              <div className="text-xs">No Image</div>
            </>
          ) : (
            <>
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-2"></div>
              <div className="text-xs">Loading...</div>
            </>
          )}
        </div>
      </div>
    );
  }

  // Error fallback
  if (imageError) {
    return (
      <div 
        className={`${baseClasses} bg-gradient-to-br from-gray-100 to-gray-200 flex flex-col items-center justify-center text-gray-600`}
        onClick={handleClick}
      >
        <div className="text-center p-4">
          <div className="text-3xl mb-2">🃏</div>
          <div className="text-sm font-medium mb-1">{card.name}</div>
          <div className="text-xs text-gray-500">{card.set_name}</div>
          <div className="text-xs text-gray-400 mt-2">Image Unavailable</div>
        </div>
      </div>
    );
  }

  // Main image
  return (
    <div className="relative">
      <img
        src={currentImageUrl}
        alt={card.name}
        className={`${baseClasses} object-cover`}
        loading={lazy ? 'lazy' : 'eager'}
        onLoad={handleImageLoad}
        onError={handleImageError}
        onClick={handleClick}
      />
      
      {/* Loading overlay */}
      {!imageLoaded && (
        <div className={`absolute inset-0 ${sizeClasses[size]} rounded-lg bg-gray-200 flex items-center justify-center`}>
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        </div>
      )}
      
      {/* Hover overlay with card info */}
      {showHover && onClick && (
        <div className="absolute inset-0 bg-black bg-opacity-0 hover:bg-opacity-20 transition-all duration-200 rounded-lg flex items-end">
          <div className="w-full p-2 bg-gradient-to-t from-black to-transparent rounded-b-lg opacity-0 hover:opacity-100 transition-opacity duration-200">
            <div className="text-white text-sm font-medium truncate">{card.name}</div>
            <div className="text-gray-300 text-xs truncate">{card.set_name}</div>
          </div>
        </div>
      )}
    </div>
  );
};

export default CardImage;
