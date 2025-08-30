import React from 'react';
import { useQuery } from 'react-query';
import { Helmet } from 'react-helmet-async';
import { 
  Users, 
  Calendar, 
  TrendingUp, 
  Target, 
  Clock, 
  CheckCircle,
  AlertCircle,
  DollarSign
} from 'lucide-react';

// Components
import KPICard from '../../components/Dashboard/KPICard';
import RecentLeadsTable from '../../components/Dashboard/RecentLeadsTable';
import UpcomingAppointments from '../../components/Dashboard/UpcomingAppointments';
import LeadsChart from '../../components/Dashboard/LeadsChart';
import ConversionChart from '../../components/Dashboard/ConversionChart';
import LoadingSpinner from '../../components/UI/LoadingSpinner';

// Services
import { dashboardService } from '../../services/dashboardService';

// Hooks
import { useTranslation } from '../../hooks/useTranslation';

// Types
import { DashboardStats, Lead, Appointment } from '../../types';

const Dashboard: React.FC = () => {
  const { t } = useTranslation();

  // Fetch dashboard data
  const { data: dashboardStats, isLoading: statsLoading } = useQuery<DashboardStats>(
    'dashboard-stats',
    dashboardService.getDashboardStats,
    {
      refetchInterval: 30000, // Refetch every 30 seconds
    }
  );

  const { data: recentLeads, isLoading: leadsLoading } = useQuery<Lead[]>(
    'recent-leads',
    dashboardService.getRecentLeads,
    {
      refetchInterval: 60000, // Refetch every minute
    }
  );

  const { data: upcomingAppointments, isLoading: appointmentsLoading } = useQuery<Appointment[]>(
    'upcoming-appointments',
    dashboardService.getUpcomingAppointments,
    {
      refetchInterval: 60000, // Refetch every minute
    }
  );

  const { data: leadsTrend, isLoading: trendLoading } = useQuery(
    'leads-trend',
    dashboardService.getLeadsTrend,
    {
      refetchInterval: 300000, // Refetch every 5 minutes
    }
  );

  const { data: conversionData, isLoading: conversionLoading } = useQuery(
    'conversion-data',
    dashboardService.getConversionData,
    {
      refetchInterval: 300000, // Refetch every 5 minutes
    }
  );

  if (statsLoading || leadsLoading || appointmentsLoading) {
    return <LoadingSpinner />;
  }

  return (
    <>
      <Helmet>
        <title>{t('dashboard.title')} | Lead Management</title>
        <meta name="description" content={t('dashboard.description')} />
      </Helmet>

      <div className="min-h-screen bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {/* Header */}
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-gray-900">
              {t('dashboard.welcome')}
            </h1>
            <p className="mt-2 text-gray-600">
              {t('dashboard.subtitle')}
            </p>
          </div>

          {/* KPI Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <KPICard
              title={t('dashboard.kpi.totalLeads')}
              value={dashboardStats?.totalLeads || 0}
              change={dashboardStats?.leadsChange || 0}
              icon={Users}
              color="blue"
            />
            <KPICard
              title={t('dashboard.kpi.qualifiedLeads')}
              value={dashboardStats?.qualifiedLeads || 0}
              change={dashboardStats?.qualifiedChange || 0}
              icon={Target}
              color="green"
            />
            <KPICard
              title={t('dashboard.kpi.conversionRate')}
              value={`${dashboardStats?.conversionRate || 0}%`}
              change={dashboardStats?.conversionChange || 0}
              icon={TrendingUp}
              color="purple"
            />
            <KPICard
              title={t('dashboard.kpi.revenue')}
              value={`€${dashboardStats?.totalRevenue?.toLocaleString() || 0}`}
              change={dashboardStats?.revenueChange || 0}
              icon={DollarSign}
              color="yellow"
            />
          </div>

          {/* Charts Row */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
            {/* Leads Trend Chart */}
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">
                {t('dashboard.charts.leadsTrend')}
              </h3>
              {trendLoading ? (
                <div className="h-64 flex items-center justify-center">
                  <LoadingSpinner />
                </div>
              ) : (
                <LeadsChart data={leadsTrend || []} />
              )}
            </div>

            {/* Conversion Chart */}
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">
                {t('dashboard.charts.conversion')}
              </h3>
              {conversionLoading ? (
                <div className="h-64 flex items-center justify-center">
                  <LoadingSpinner />
                </div>
              ) : (
                <ConversionChart data={conversionData || []} />
              )}
            </div>
          </div>

          {/* Tables Row */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* Recent Leads */}
            <div className="bg-white rounded-lg shadow">
              <div className="px-6 py-4 border-b border-gray-200">
                <h3 className="text-lg font-semibold text-gray-900">
                  {t('dashboard.tables.recentLeads')}
                </h3>
              </div>
              <div className="p-6">
                {leadsLoading ? (
                  <LoadingSpinner />
                ) : (
                  <RecentLeadsTable leads={recentLeads || []} />
                )}
              </div>
            </div>

            {/* Upcoming Appointments */}
            <div className="bg-white rounded-lg shadow">
              <div className="px-6 py-4 border-b border-gray-200">
                <h3 className="text-lg font-semibold text-gray-900">
                  {t('dashboard.tables.upcomingAppointments')}
                </h3>
              </div>
              <div className="p-6">
                {appointmentsLoading ? (
                  <LoadingSpinner />
                ) : (
                  <UpcomingAppointments appointments={upcomingAppointments || []} />
                )}
              </div>
            </div>
          </div>

          {/* Quick Actions */}
          <div className="mt-8 bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">
              {t('dashboard.quickActions.title')}
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <button className="flex items-center justify-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500">
                <Users className="w-4 h-4 mr-2" />
                {t('dashboard.quickActions.addLead')}
              </button>
              <button className="flex items-center justify-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-green-600 hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-green-500">
                <Calendar className="w-4 h-4 mr-2" />
                {t('dashboard.quickActions.scheduleAppointment')}
              </button>
              <button className="flex items-center justify-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-purple-600 hover:bg-purple-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-purple-500">
                <TrendingUp className="w-4 h-4 mr-2" />
                {t('dashboard.quickActions.viewAnalytics')}
              </button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
};

export default Dashboard;
