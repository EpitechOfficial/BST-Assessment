import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import '@testing-library/jest-dom';
import StarRating from '../components/StarRating';

describe('StarRating Component', () => {
  test('renders 5 stars', () => {
    render(<StarRating rating={0} readOnly />);
    const stars = screen.getAllByText('★');
    expect(stars).toHaveLength(5);
  });

  test('displays correct rating', () => {
    render(<StarRating rating={3} readOnly />);
    const stars = screen.getAllByText('★');
    
    // First 3 stars should be filled
    expect(stars[0]).toHaveClass('filled');
    expect(stars[1]).toHaveClass('filled');
    expect(stars[2]).toHaveClass('filled');
    
    // Last 2 stars should not be filled
    expect(stars[3]).not.toHaveClass('filled');
    expect(stars[4]).not.toHaveClass('filled');
  });

  test('calls onRatingChange when star is clicked', () => {
    const mockOnRatingChange = jest.fn();
    render(<StarRating rating={0} onRatingChange={mockOnRatingChange} />);
    
    const thirdStar = screen.getAllByText('★')[2];
    fireEvent.click(thirdStar);
    
    expect(mockOnRatingChange).toHaveBeenCalledWith(3);
  });

  test('does not call onRatingChange when readOnly', () => {
    const mockOnRatingChange = jest.fn();
    render(<StarRating rating={0} readOnly onRatingChange={mockOnRatingChange} />);
    
    const thirdStar = screen.getAllByText('★')[2];
    fireEvent.click(thirdStar);
    
    expect(mockOnRatingChange).not.toHaveBeenCalled();
  });

  test('shows hover effect when not readOnly', () => {
    render(<StarRating rating={2} />);
    const stars = screen.getAllByText('★');
    
    // Hover over 4th star
    fireEvent.mouseEnter(stars[3]);
    
    // First 4 stars should be filled due to hover
    expect(stars[0]).toHaveClass('filled');
    expect(stars[1]).toHaveClass('filled');
    expect(stars[2]).toHaveClass('filled');
    expect(stars[3]).toHaveClass('filled');
    expect(stars[4]).not.toHaveClass('filled');
  });
});
