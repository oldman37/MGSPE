import { Building2, ChevronDown, Menu, X } from 'lucide-react';
import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import type { District } from '../types';
import { cn } from '../lib/utils';

interface HeaderProps {
  districts: District[];
  selectedDistrict: District | null;
  onDistrictChange: (district: District) => void;
}

/**
 * Modern Header Component - 2026 Design
 * Features:
 * - Enhanced visual design with improved contrast ratios  * - Responsive mobile menu
 * - Smooth animations and transitions
 * - WCAG 2.2 AA compliant
 * - Accessible keyboard navigation
 */
export function Header({ districts, selectedDistrict, onDistrictChange }: HeaderProps) {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const location = useLocation();

  return (
    <header className="bg-navy-900 shadow-lg sticky top-0 z-40">
      <div className="max-w-[1600px] mx-auto px-4 sm:px-6">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-gold-500 rounded-lg flex items-center justify-center shadow-md hover:shadow-glow transition-shadow">
              <Building2 className="w-5 h-5 text-navy-900" aria-hidden="true" />
            </div>
            <div>
              <span className="text-xl font-bold text-white tracking-tight">MGSPE</span>
              <p className="text-xs text-navy-400 hidden sm:block">Municipal Growth & Sustainability</p>
            </div>
          </div>

          {/* Desktop Navigation */}
          <nav className="hidden lg:flex items-center gap-1" aria-label="Main navigation">
            <Link
              to="/"
              className={cn(
                "px-4 py-2 text-sm font-medium rounded-lg transition-colors",
                location.pathname === '/' 
                  ? "text-white bg-navy-800" 
                  : "text-navy-300 hover:text-white hover:bg-navy-800"
              )}
              aria-current={location.pathname === '/' ? 'page' : undefined}
            >
              Dashboard
            </Link>
            <Link
              to="/data-management"
              className={cn(
                "px-4 py-2 text-sm font-medium rounded-lg transition-colors",
                location.pathname === '/data-management' 
                  ? "text-white bg-navy-800" 
                  : "text-navy-300 hover:text-white hover:bg-navy-800"
              )}
              aria-current={location.pathname === '/data-management' ? 'page' : undefined}
            >
              Data Management
            </Link>
            <a 
              href="#scenarios" 
              className="px-4 py-2 text-sm font-medium text-navy-300 hover:text-white hover:bg-navy-800 rounded-lg transition-colors"
            >
              Scenarios
            </a>
            <a 
              href="#reports" 
              className="px-4 py-2 text-sm font-medium text-navy-300 hover:text-white hover:bg-navy-800 rounded-lg transition-colors"
            >
              Reports
            </a>
            <a 
              href="#settings" 
              className="px-4 py-2 text-sm font-medium text-navy-300 hover:text-white hover:bg-navy-800 rounded-lg transition-colors"
            >
              Settings
            </a>
          </nav>

          {/* Right side */}
          <div className="flex items-center gap-3 sm:gap-4">
            {/* District Selector */}
            <div className="relative hidden sm:block">
              <label htmlFor="district-selector" className="sr-only">
                Select District
              </label>
              <select
                id="district-selector"
                value={selectedDistrict?.id || ''}
                onChange={(e) => {
                  const district = districts.find(d => d.id === e.target.value);
                  if (district) onDistrictChange(district);
                }}
                className={cn(
                  "appearance-none bg-navy-800 border border-navy-700 rounded-lg",
                  "pl-4 pr-10 py-2.5 text-sm font-medium text-white",
                  "hover:bg-navy-700 hover:border-navy-600",
                  "focus:outline-none focus:ring-2 focus:ring-gold-500 focus:border-transparent",
                  "cursor-pointer min-w-[180px] transition-all"
                )}
              >
                {districts.map((district) => (
                  <option key={district.id} value={district.id}>
                    {district.name}
                  </option>
                ))}
              </select>
              <ChevronDown 
                className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-navy-400 pointer-events-none" 
                aria-hidden="true"
              />
            </div>

            {/* User Avatar */}
            <button 
              className={cn(
                "w-9 h-9 bg-gold-500 text-navy-900 rounded-full",
                "flex items-center justify-center text-sm font-bold",
                "hover:bg-gold-400 hover:shadow-glow",
                "transition-all shadow-md",
                "focus:outline-none focus:ring-2 focus:ring-gold-500 focus:ring-offset-2 focus:ring-offset-navy-900"
              )}
              aria-label="User menu"
            >
              JD
            </button>

            {/* Mobile menu button */}
            <button
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className={cn(
                "lg:hidden p-2 rounded-lg text-navy-300 hover:text-white hover:bg-navy-800",
                "transition-colors focus:outline-none focus:ring-2 focus:ring-gold-500"
              )}
              aria-expanded={mobileMenuOpen}
              aria-label="Toggle mobile menu"
            >
              {mobileMenuOpen ? (
                <X className="w-6 h-6" aria-hidden="true" />
              ) : (
                <Menu className="w-6 h-6" aria-hidden="true" />
              )}
            </button>
          </div>
        </div>

        {/* Mobile Navigation */}
        {mobileMenuOpen && (
          <div className="lg:hidden py-4 border-t border-navy-800 animate-slide-in">
            <nav className="space-y-1" aria-label="Mobile navigation">
              <Link
                to="/"
                className={cn(
                  "block px-4 py-3 text-sm font-medium rounded-lg transition-colors",
                  location.pathname === '/' 
                    ? "text-white bg-navy-800" 
                    : "text-navy-300 hover:text-white hover:bg-navy-800"
                )}
                aria-current={location.pathname === '/' ? 'page' : undefined}
              >
                Dashboard
              </Link>
              <Link
                to="/data-management"
                className={cn(
                  "block px-4 py-3 text-sm font-medium rounded-lg transition-colors",
                  location.pathname === '/data-management' 
                    ? "text-white bg-navy-800" 
                    : "text-navy-300 hover:text-white hover:bg-navy-800"
                )}
                aria-current={location.pathname === '/data-management' ? 'page' : undefined}
              >
                Data Management
              </Link>
              <a 
                href="#scenarios" 
                className="block px-4 py-3 text-sm font-medium text-navy-300 hover:text-white hover:bg-navy-800 rounded-lg transition-colors"
              >
                Scenarios
              </a>
              <a 
                href="#reports" 
                className="block px-4 py-3 text-sm font-medium text-navy-300 hover:text-white hover:bg-navy-800 rounded-lg transition-colors"
              >
                Reports
              </a>
              <a 
                href="#settings" 
                className="block px-4 py-3 text-sm font-medium text-navy-300 hover:text-white hover:bg-navy-800 rounded-lg transition-colors"
              >
                Settings
              </a>
              
              {/* Mobile District Selector */}
              <div className="pt-2">
                <label htmlFor="district-selector-mobile" className="block text-xs font-medium text-navy-400 px-4 mb-2">
                  Select District
                </label>
                <select
                  id="district-selector-mobile"
                  value={selectedDistrict?.id || ''}
                  onChange={(e) => {
                    const district = districts.find(d => d.id === e.target.value);
                    if (district) onDistrictChange(district);
                  }}
                  className={cn(
                    "w-full appearance-none bg-navy-800 border border-navy-700 rounded-lg",
                    "px-4 py-3 text-sm font-medium text-white",
                    "focus:outline-none focus:ring-2 focus:ring-gold-500"
                  )}
                >
                  {districts.map((district) => (
                    <option key={district.id} value={district.id}>
                      {district.name}
                    </option>
                  ))}
                </select>
              </div>
            </nav>
          </div>
        )}
      </div>
    </header>
  );
}

