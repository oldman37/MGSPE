import * as React from 'react';
import { cn } from '../../lib/utils';

/* 
 * Loading Skeleton Component
 * Provides animated loading placeholders for content
 * Follows modern 2026 design patterns with shimmer animation
 */

interface SkeletonProps extends React.HTMLAttributes<HTMLDivElement> {
  className?: string;
}

/**
 * Base skeleton component with shimmer animation
 * Use for creating loading placeholders
 */
export function Skeleton({ className, ...props }: SkeletonProps) {
  return (
    <div
      className={cn('skeleton rounded-md bg-navy-100', className)}
      {...props}
    />
  );
}

/**
 * KPI Card skeleton for loading states
 */
export function SkeletonCard() {
  return (
    <div className="bg-white rounded-xl p-5 shadow-card border border-gray-100">
      <div className="flex items-start justify-between">
        <div className="flex-1 space-y-3">
          <Skeleton className="h-4 w-24" />
          <Skeleton className="h-8 w-32" />
          <Skeleton className="h-3 w-28" />
        </div>
        <Skeleton className="h-12 w-12 rounded-xl" />
      </div>
    </div>
  );
}

/**
 * Chart skeleton for loading states
 */
export function SkeletonChart() {
  return (
    <div className="bg-white rounded-xl shadow-card border border-gray-100 overflow-hidden">
      <div className="px-6 py-4 bg-navy-900">
        <Skeleton className="h-5 w-48 bg-navy-700" />
        <Skeleton className="h-3 w-32 mt-2 bg-navy-800" />
      </div>
      <div className="p-6">
        <div className="h-72 flex items-end justify-between gap-2">
          {Array.from({ length: 10 }).map((_, i) => (
            <Skeleton
              key={i}
              className="w-full"
              style={{ height: `${Math.random() * 60 + 40}%` }}
            />
          ))}
        </div>
      </div>
    </div>
  );
}

/**
 * Table skeleton for loading states
 */
export function SkeletonTable({ rows = 5 }: { rows?: number }) {
  return (
    <div className="bg-white rounded-xl shadow-card border border-gray-100 overflow-hidden">
      <div className="px-6 py-4 bg-navy-50 border-b border-navy-200">
        <div className="flex gap-4">
          <Skeleton className="h-4 w-20" />
          <Skeleton className="h-4 w-24" />
          <Skeleton className="h-4 w-24" />
          <Skeleton className="h-4 w-24" />
        </div>
      </div>
      <div className="divide-y divide-navy-100">
        {Array.from({ length: rows }).map((_, i) => (
          <div key={i} className="px-6 py-4 flex gap-4">
            <Skeleton className="h-4 w-20" />
            <Skeleton className="h-4 w-24" />
            <Skeleton className="h-4 w-24" />
            <Skeleton className="h-4 w-24" />
          </div>
        ))}
      </div>
    </div>
  );
}
