'use client';

import React, { useState, useMemo } from 'react';
import { Feature, FilterConfig, SortConfig, SortField, SortDirection } from '@/types/feature';
import { mockFeatures, categories, statuses, complexities } from '@/lib/mockData';
import {
  Search,
  Filter,
  ArrowUpDown,
  ChevronDown,
  ChevronUp,
  Trash2,
  Edit,
  MoreHorizontal,
  CheckSquare,
  Square,
  TrendingUp,
  Calendar,
  Target,
  Zap
} from 'lucide-react';

const FeatureBacklog: React.FC = () => {
  const [features] = useState<Feature[]>(mockFeatures);
  const [selectedFeatures, setSelectedFeatures] = useState<Set<string>>(new Set());
  const [filterConfig, setFilterConfig] = useState<FilterConfig>({
    search: '',
    category: 'All',
    status: 'All',
    complexity: 'All',
    priorityMin: 1,
    priorityMax: 5,
  });
  const [sortConfig, setSortConfig] = useState<SortConfig>({
    field: 'priority',
    direction: 'asc',
  });
  const [showFilters, setShowFilters] = useState(false);

  // Filter and sort features
  const filteredAndSortedFeatures = useMemo(() => {
    let result = [...features];

    // Apply filters
    if (filterConfig.search) {
      const searchLower = filterConfig.search.toLowerCase();
      result = result.filter(
        (f) =>
          f.title.toLowerCase().includes(searchLower) ||
          f.description.toLowerCase().includes(searchLower)
      );
    }

    if (filterConfig.category !== 'All') {
      result = result.filter((f) => f.category === filterConfig.category);
    }

    if (filterConfig.status !== 'All') {
      result = result.filter((f) => f.status === filterConfig.status);
    }

    if (filterConfig.complexity !== 'All') {
      result = result.filter((f) => f.complexity === filterConfig.complexity);
    }

    result = result.filter(
      (f) => f.priority >= filterConfig.priorityMin && f.priority <= filterConfig.priorityMax
    );

    // Apply sorting
    result.sort((a, b) => {
      let comparison = 0;
      switch (sortConfig.field) {
        case 'title':
          comparison = a.title.localeCompare(b.title);
          break;
        case 'category':
          comparison = a.category.localeCompare(b.category);
          break;
        case 'priority':
          comparison = a.priority - b.priority;
          break;
        case 'score':
          comparison = (a.prioritizationScore || 0) - (b.prioritizationScore || 0);
          break;
        case 'complexity':
          const complexityOrder = { simple: 1, moderate: 2, complex: 3 };
          comparison = complexityOrder[a.complexity] - complexityOrder[b.complexity];
          break;
        case 'status':
          comparison = a.status.localeCompare(b.status);
          break;
        case 'createdAt':
          comparison = new Date(a.createdAt).getTime() - new Date(b.createdAt).getTime();
          break;
      }
      return sortConfig.direction === 'asc' ? comparison : -comparison;
    });

    return result;
  }, [features, filterConfig, sortConfig]);

  // Handle sort click
  const handleSort = (field: SortField) => {
    setSortConfig((prev) => ({
      field,
      direction: prev.field === field && prev.direction === 'asc' ? 'desc' : 'asc',
    }));
  };

  // Handle select all
  const handleSelectAll = () => {
    if (selectedFeatures.size === filteredAndSortedFeatures.length) {
      setSelectedFeatures(new Set());
    } else {
      setSelectedFeatures(new Set(filteredAndSortedFeatures.map((f) => f.id)));
    }
  };

  // Handle feature selection
  const handleSelectFeature = (id: string) => {
    const newSelected = new Set(selectedFeatures);
    if (newSelected.has(id)) {
      newSelected.delete(id);
    } else {
      newSelected.add(id);
    }
    setSelectedFeatures(newSelected);
  };

  // Bulk operations
  const handleBulkDelete = () => {
    if (confirm(`Delete ${selectedFeatures.size} selected features?`)) {
      // In a real app, this would delete from the database
      console.log('Deleting features:', Array.from(selectedFeatures));
      setSelectedFeatures(new Set());
    }
  };

  const handleBulkStatusChange = (status: Feature['status']) => {
    console.log(`Changing status to ${status} for:`, Array.from(selectedFeatures));
    setSelectedFeatures(new Set());
  };

  const handleClearFilters = () => {
    setFilterConfig({
      search: '',
      category: 'All',
      status: 'All',
      complexity: 'All',
      priorityMin: 1,
      priorityMax: 5,
    });
  };

  // Get status badge color
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'in_progress':
        return 'bg-blue-100 text-blue-800';
      case 'completed':
        return 'bg-green-100 text-green-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  // Get complexity badge color
  const getComplexityColor = (complexity: string) => {
    switch (complexity) {
      case 'simple':
        return 'bg-green-100 text-green-800';
      case 'moderate':
        return 'bg-yellow-100 text-yellow-800';
      case 'complex':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Feature Backlog</h1>
          <p className="text-gray-600">
            Manage and prioritize your product features with RICE scoring and bulk operations
          </p>
        </div>

        {/* Toolbar */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4 mb-6">
          <div className="flex flex-wrap gap-4 items-center justify-between">
            {/* Search */}
            <div className="relative flex-1 min-w-[200px]">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
              <input
                type="text"
                placeholder="Search features..."
                value={filterConfig.search}
                onChange={(e) => setFilterConfig({ ...filterConfig, search: e.target.value })}
                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm"
              />
            </div>

            {/* Filter Toggle */}
            <button
              onClick={() => setShowFilters(!showFilters)}
              className={`flex items-center gap-2 px-4 py-2 rounded-lg border transition-colors ${
                showFilters
                  ? 'bg-blue-50 border-blue-200 text-blue-700'
                  : 'bg-white border-gray-300 text-gray-700 hover:bg-gray-50'
              }`}
            >
              <Filter className="w-4 h-4" />
              <span className="text-sm font-medium">Filters</span>
              {showFilters ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
            </button>

            {/* Bulk Actions */}
            {selectedFeatures.size > 0 && (
              <div className="flex items-center gap-2">
                <span className="text-sm text-gray-600">
                  {selectedFeatures.size} selected
                </span>
                <button
                  onClick={() => handleBulkStatusChange('in_progress')}
                  className="px-3 py-1.5 bg-blue-100 text-blue-700 rounded-lg text-sm font-medium hover:bg-blue-200 transition-colors"
                >
                  Move to In Progress
                </button>
                <button
                  onClick={() => handleBulkStatusChange('completed')}
                  className="px-3 py-1.5 bg-green-100 text-green-700 rounded-lg text-sm font-medium hover:bg-green-200 transition-colors"
                >
                  Mark Complete
                </button>
                <button
                  onClick={handleBulkDelete}
                  className="px-3 py-1.5 bg-red-100 text-red-700 rounded-lg text-sm font-medium hover:bg-red-200 transition-colors"
                >
                  Delete
                </button>
              </div>
            )}
          </div>

          {/* Filter Panel */}
          {showFilters && (
            <div className="mt-4 pt-4 border-t border-gray-200">
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
                {/* Category Filter */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Category
                  </label>
                  <select
                    value={filterConfig.category}
                    onChange={(e) =>
                      setFilterConfig({ ...filterConfig, category: e.target.value })
                    }
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm"
                  >
                    {categories.map((cat) => (
                      <option key={cat} value={cat}>
                        {cat}
                      </option>
                    ))}
                  </select>
                </div>

                {/* Status Filter */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
                  <select
                    value={filterConfig.status}
                    onChange={(e) =>
                      setFilterConfig({ ...filterConfig, status: e.target.value })
                    }
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm"
                  >
                    {statuses.map((status) => (
                      <option key={status} value={status}>
                        {status.charAt(0).toUpperCase() + status.slice(1).replace('_', ' ')}
                      </option>
                    ))}
                  </select>
                </div>

                {/* Complexity Filter */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Complexity
                  </label>
                  <select
                    value={filterConfig.complexity}
                    onChange={(e) =>
                      setFilterConfig({ ...filterConfig, complexity: e.target.value })
                    }
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm"
                  >
                    {complexities.map((comp) => (
                      <option key={comp} value={comp}>
                        {comp.charAt(0).toUpperCase() + comp.slice(1)}
                      </option>
                    ))}
                  </select>
                </div>

                {/* Priority Range */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Priority Range
                  </label>
                  <div className="flex items-center gap-2">
                    <input
                      type="number"
                      min="1"
                      max="5"
                      value={filterConfig.priorityMin}
                      onChange={(e) =>
                        setFilterConfig({
                          ...filterConfig,
                          priorityMin: parseInt(e.target.value) || 1,
                        })
                      }
                      className="w-full px-2 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm"
                    />
                    <span className="text-gray-500">-</span>
                    <input
                      type="number"
                      min="1"
                      max="5"
                      value={filterConfig.priorityMax}
                      onChange={(e) =>
                        setFilterConfig({
                          ...filterConfig,
                          priorityMax: parseInt(e.target.value) || 5,
                        })
                      }
                      className="w-full px-2 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm"
                    />
                  </div>
                </div>

                {/* Clear Filters */}
                <div className="flex items-end">
                  <button
                    onClick={handleClearFilters}
                    className="w-full px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors text-sm font-medium"
                  >
                    Clear Filters
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Sort Headers */}
        <div className="bg-white rounded-t-lg border border-gray-200 border-b-0 px-4 py-3">
          <div className="flex items-center gap-4">
            <div className="w-8">
              <button
                onClick={handleSelectAll}
                className="p-1 hover:bg-gray-100 rounded transition-colors"
              >
                {selectedFeatures.size === filteredAndSortedFeatures.length &&
                filteredAndSortedFeatures.length > 0 ? (
                  <CheckSquare className="w-4 h-4 text-blue-600" />
                ) : (
                  <Square className="w-4 h-4 text-gray-400" />
                )}
              </button>
            </div>
            <button
              onClick={() => handleSort('title')}
              className="flex items-center gap-2 text-sm font-medium text-gray-600 hover:text-gray-900"
            >
              Feature
              {sortConfig.field === 'title' &&
                (sortConfig.direction === 'asc' ? (
                  <ChevronUp className="w-3 h-3" />
                ) : (
                  <ChevronDown className="w-3 h-3" />
                ))}
            </button>
            <button
              onClick={() => handleSort('category')}
              className="flex items-center gap-1 text-sm font-medium text-gray-600 hover:text-gray-900"
            >
              Category
              {sortConfig.field === 'category' &&
                (sortConfig.direction === 'asc' ? (
                  <ChevronUp className="w-3 h-3" />
                ) : (
                  <ChevronDown className="w-3 h-3" />
                ))}
            </button>
            <button
              onClick={() => handleSort('status')}
              className="flex items-center gap-1 text-sm font-medium text-gray-600 hover:text-gray-900"
            >
              Status
              {sortConfig.field === 'status' &&
                (sortConfig.direction === 'asc' ? (
                  <ChevronUp className="w-3 h-3" />
                ) : (
                  <ChevronDown className="w-3 h-3" />
                ))}
            </button>
            <button
              onClick={() => handleSort('priority')}
              className="flex items-center gap-1 text-sm font-medium text-gray-600 hover:text-gray-900"
            >
              Priority
              {sortConfig.field === 'priority' &&
                (sortConfig.direction === 'asc' ? (
                  <ChevronUp className="w-3 h-3" />
                ) : (
                  <ChevronDown className="w-3 h-3" />
                ))}
            </button>
            <button
              onClick={() => handleSort('score')}
              className="flex items-center gap-1 text-sm font-medium text-gray-600 hover:text-gray-900"
            >
              <TrendingUp className="w-3 h-3" />
              RICE Score
              {sortConfig.field === 'score' &&
                (sortConfig.direction === 'asc' ? (
                  <ChevronUp className="w-3 h-3" />
                ) : (
                  <ChevronDown className="w-3 h-3" />
                ))}
            </button>
            <button
              onClick={() => handleSort('complexity')}
              className="flex items-center gap-1 text-sm font-medium text-gray-600 hover:text-gray-900"
            >
              Complexity
              {sortConfig.field === 'complexity' &&
                (sortConfig.direction === 'asc' ? (
                  <ChevronUp className="w-3 h-3" />
                ) : (
                  <ChevronDown className="w-3 h-3" />
                ))}
            </button>
            <div className="w-20"></div>
          </div>
        </div>

        {/* Feature List */}
        <div className="bg-white rounded-b-lg border border-gray-200 divide-y divide-gray-200">
          {filteredAndSortedFeatures.length === 0 ? (
            <div className="px-4 py-12 text-center">
              <Target className="w-12 h-12 text-gray-300 mx-auto mb-4" />
              <p className="text-gray-500">No features found matching your criteria</p>
            </div>
          ) : (
            filteredAndSortedFeatures.map((feature) => (
              <div
                key={feature.id}
                className={`px-4 py-4 hover:bg-gray-50 transition-colors ${
                  selectedFeatures.has(feature.id) ? 'bg-blue-50' : ''
                }`}
              >
                <div className="flex items-center gap-4">
                  {/* Selection checkbox */}
                  <div className="w-8">
                    <button
                      onClick={() => handleSelectFeature(feature.id)}
                      className="p-1 hover:bg-gray-100 rounded transition-colors"
                    >
                      {selectedFeatures.has(feature.id) ? (
                        <CheckSquare className="w-4 h-4 text-blue-600" />
                      ) : (
                        <Square className="w-4 h-4 text-gray-400" />
                      )}
                    </button>
                  </div>

                  {/* Feature info */}
                  <div className="flex-1 min-w-0">
                    <h3 className="text-sm font-medium text-gray-900 truncate">
                      {feature.title}
                    </h3>
                    <p className="text-xs text-gray-500 truncate">{feature.description}</p>
                  </div>

                  {/* Category */}
                  <div className="w-20">
                    <span className="text-xs text-gray-600">{feature.category}</span>
                  </div>

                  {/* Status */}
                  <div className="w-28">
                    <span
                      className={`inline-flex px-2 py-1 text-xs font-medium rounded-full ${getStatusColor(
                        feature.status
                      )}`}
                    >
                      {feature.status.replace('_', ' ')}
                    </span>
                  </div>

                  {/* Priority */}
                  <div className="w-20">
                    <div className="flex items-center gap-1">
                      <Target className="w-3 h-3 text-gray-400" />
                      <span className="text-sm font-medium text-gray-700">
                        {feature.priority}
                      </span>
                    </div>
                  </div>

                  {/* RICE Score */}
                  <div className="w-32">
                    <div className="flex items-center gap-2">
                      <div className="flex-1">
                        <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
                          <div
                            className="h-full bg-gradient-to-r from-blue-500 to-blue-600 rounded-full"
                            style={{
                              width: `${Math.min((feature.riceScore?.score || 0) / 2, 100)}%`,
                            }}
                          />
                        </div>
                      </div>
                      <span className="text-sm font-bold text-gray-700">
                        {feature.riceScore?.score.toFixed(0) || 'N/A'}
                      </span>
                    </div>
                    {feature.riceScore && (
                      <div className="flex gap-1 mt-1">
                        <span className="text-[10px] text-gray-400">
                          R:{feature.riceScore.reach}
                        </span>
                        <span className="text-[10px] text-gray-400">
                          I:{feature.riceScore.impact}
                        </span>
                        <span className="text-[10px] text-gray-400">
                          C:{feature.riceScore.confidence}%
                        </span>
                        <span className="text-[10px] text-gray-400">
                          E:{feature.riceScore.effort}
                        </span>
                      </div>
                    )}
                  </div>

                  {/* Complexity */}
                  <div className="w-24">
                    <span
                      className={`inline-flex px-2 py-1 text-xs font-medium rounded-full ${getComplexityColor(
                        feature.complexity
                      )}`}
                    >
                      {feature.complexity}
                    </span>
                  </div>

                  {/* Actions */}
                  <div className="w-20 flex items-center gap-1">
                    <button className="p-1.5 text-gray-400 hover:text-blue-600 hover:bg-blue-50 rounded transition-colors">
                      <Edit className="w-4 h-4" />
                    </button>
                    <button className="p-1.5 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded transition-colors">
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              </div>
            ))
          )}
        </div>

        {/* Footer */}
        <div className="mt-4 text-sm text-gray-500 text-center">
          Showing {filteredAndSortedFeatures.length} of {features.length} features
          {selectedFeatures.size > 0 && ` • ${selectedFeatures.size} selected`}
        </div>
      </div>
    </div>
  );
};

export default FeatureBacklog;
