import React, { useState, useEffect, useCallback } from 'react';
import { BarChart3, Download, Calendar, TrendingUp, Award, Users } from 'lucide-react';
import api from '../../api/axios';

const DATE_RANGES = [
  { id: 'today', label: 'Today' },
  { id: 'yesterday', label: 'Yesterday' },
  { id: '7d', label: 'Last 7 Days' },
  { id: '30d', label: 'Last 30 Days' },
  { id: 'this_month', label: 'This Month' },
  { id: 'prev_month', label: 'Previous Month' },
  { id: 'this_year', label: 'This Year' },
  { id: 'all', label: 'All Time' },
  { id: 'custom', label: 'Custom Range' },
];

const AdminAnalyticsSection = ({ mode = 'analytics' }) => {
  const [range, setRange] = useState('30d');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [reports, setReports] = useState(null);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams({ range });
      if (range === 'custom' && startDate && endDate) {
        params.set('start_date', startDate);
        params.set('end_date', endDate);
      }
      const [repRes, stRes] = await Promise.all([
        api.get(`dashboard/reports/?${params.toString()}`),
        api.get(`dashboard/stats/?${params.toString()}`),
      ]);
      setReports(repRes.data);
      setStats(stRes.data);
    } catch (err) {
      console.error('Failed to load analytics', err);
    } finally {
      setLoading(false);
    }
  }, [range, startDate, endDate]);

  useEffect(() => {
    if (range !== 'custom' || (startDate && endDate)) {
      loadData();
    }
  }, [loadData, range, startDate, endDate]);

  const handleExport = async (type) => {
    try {
      const res = await api.get(`dashboard/reports/export/?type=${type}`, { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const a = document.createElement('a');
      a.href = url;
      a.setAttribute('download', `techbazaar_${type}_report.csv`);
      document.body.appendChild(a);
      a.click();
      a.remove();
    } catch {
      alert('Failed to export report');
    }
  };

  const kpis = reports?.kpis || {};
  const summary = reports?.summary || {};
  const chartPoints = stats?.sales_chart || [];
  const maxSale = Math.max(1, ...chartPoints.map((p) => p.sales || 0));

  return (
    <div className="space-y-6">
      {/* Date Filter Bar */}
      <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-sm font-black text-slate-900 flex items-center gap-2">
            <Calendar className="w-4 h-4 text-[#B48200]" />
            {mode === 'reports' ? 'Sales, Tax & Business Reports' : 'Real-Time Sales & Revenue Analytics'}
          </h2>
          <p className="text-xs text-slate-500">100% live PostgreSQL order &amp; payment data — zero synthetic figures</p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <select value={range} onChange={(e) => setRange(e.target.value)} className="text-xs font-bold p-2 border border-slate-300 rounded-xl bg-white">
            {DATE_RANGES.map((r) => <option key={r.id} value={r.id}>{r.label}</option>)}
          </select>
          {range === 'custom' && (
            <div className="flex items-center gap-1.5">
              <input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} className="text-xs p-2 border rounded-xl" />
              <span className="text-xs text-slate-400">to</span>
              <input type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} className="text-xs p-2 border rounded-xl" />
            </div>
          )}
        </div>
      </div>

      {/* Export Buttons */}
      <div className="flex flex-wrap gap-2">
        {[
          { id: 'sales', label: 'Sales CSV' },
          { id: 'products', label: 'Product-Wise CSV' },
          { id: 'categories', label: 'Category-Wise CSV' },
          { id: 'customers', label: 'Customer-Wise CSV' },
          { id: 'tax', label: 'GST Tax CSV' },
          { id: 'inventory', label: 'Inventory Valuation CSV' },
        ].map((btn) => (
          <button
            key={btn.id}
            type="button"
            onClick={() => handleExport(btn.id)}
            className="px-3.5 py-2 bg-slate-900 hover:bg-black text-white rounded-xl text-xs font-bold flex items-center gap-1.5"
          >
            <Download className="w-3.5 h-3.5 text-[#FFBE00]" />
            <span>{btn.label}</span>
          </button>
        ))}
      </div>

      {loading ? (
        <div className="p-12 text-center text-xs text-slate-500 bg-white rounded-2xl border">Computing PostgreSQL analytics...</div>
      ) : (
        <>
          {/* KPI Summary Grid */}
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-4">
            <div className="bg-white p-4 rounded-2xl border border-slate-200">
              <span className="text-[10px] font-bold uppercase text-slate-500">Gross Sales</span>
              <p className="text-xl font-black text-slate-900">₹{Number(summary.gross_sales || 0).toLocaleString('en-IN')}</p>
            </div>
            <div className="bg-white p-4 rounded-2xl border border-slate-200">
              <span className="text-[10px] font-bold uppercase text-slate-500">Total Units Sold</span>
              <p className="text-xl font-black text-slate-900">{kpis.total_units_sold || 0}</p>
            </div>
            <div className="bg-white p-4 rounded-2xl border border-slate-200">
              <span className="text-[10px] font-bold uppercase text-slate-500">Avg Order Value</span>
              <p className="text-xl font-black text-slate-900">₹{Number(kpis.average_order_value || 0).toLocaleString('en-IN')}</p>
            </div>
            <div className="bg-white p-4 rounded-2xl border border-slate-200">
              <span className="text-[10px] font-bold uppercase text-slate-500">Discounts Given</span>
              <p className="text-xl font-black text-amber-700">₹{Number(kpis.total_discounts_given || 0).toLocaleString('en-IN')}</p>
            </div>
            <div className="bg-white p-4 rounded-2xl border border-slate-200">
              <span className="text-[10px] font-bold uppercase text-slate-500">Total Refunds</span>
              <p className="text-xl font-black text-rose-700">₹{Number(kpis.total_refunds || 0).toLocaleString('en-IN')}</p>
            </div>
          </div>

          {/* Highlight Insights */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="bg-white p-4 rounded-2xl border border-slate-200 space-y-1">
              <span className="text-[10px] font-bold uppercase text-emerald-700 flex items-center gap-1"><Award className="w-3.5 h-3.5" /> Highest Selling Product</span>
              <p className="text-xs font-black text-slate-900 truncate">{kpis.highest_selling_product?.product_name || 'No sales in range'}</p>
              <p className="text-[11px] text-slate-500">{kpis.highest_selling_product ? `${kpis.highest_selling_product.units_sold} units` : '—'}</p>
            </div>
            <div className="bg-white p-4 rounded-2xl border border-slate-200 space-y-1">
              <span className="text-[10px] font-bold uppercase text-blue-700 flex items-center gap-1"><TrendingUp className="w-3.5 h-3.5" /> Highest Revenue Product</span>
              <p className="text-xs font-black text-slate-900 truncate">{kpis.highest_revenue_product?.product_name || 'No sales in range'}</p>
              <p className="text-[11px] text-slate-500">{kpis.highest_revenue_product ? `₹${Number(kpis.highest_revenue_product.total_revenue).toLocaleString('en-IN')}` : '—'}</p>
            </div>
            <div className="bg-white p-4 rounded-2xl border border-slate-200 space-y-1">
              <span className="text-[10px] font-bold uppercase text-slate-500">Lowest Selling (Sold)</span>
              <p className="text-xs font-black text-slate-900 truncate">{kpis.lowest_selling_product?.product_name || '—'}</p>
              <p className="text-[11px] text-slate-500">{kpis.lowest_selling_product ? `${kpis.lowest_selling_product.units_sold} units` : '—'}</p>
            </div>
            <div className="bg-white p-4 rounded-2xl border border-slate-200 space-y-1">
              <span className="text-[10px] font-bold uppercase text-[#B48200]">Most Popular Category</span>
              <p className="text-xs font-black text-slate-900 truncate">{kpis.most_popular_category?.product__category__name || '—'}</p>
              <p className="text-[11px] text-slate-500">{kpis.most_popular_category ? `${kpis.most_popular_category.units_sold} units sold` : '—'}</p>
            </div>
          </div>

          {/* Real Revenue Trend Chart */}
          <div className="bg-white p-6 rounded-2xl border border-slate-200 space-y-4">
            <h3 className="text-sm font-black text-slate-900 flex items-center gap-2">
              <BarChart3 className="w-4 h-4 text-[#B48200]" /> Revenue Trend ({chartPoints.length} days)
            </h3>
            <div className="flex items-end gap-1.5 h-44 overflow-x-auto pb-2">
              {chartPoints.map((pt, idx) => {
                const h = pt.sales > 0 ? Math.max(8, Math.round((pt.sales / maxSale) * 100)) : 2;
                return (
                  <div key={idx} className="flex-1 min-w-[22px] flex flex-col items-center h-full justify-end group" title={`${pt.date}: ₹${pt.sales} (${pt.orders} orders)`}>
                    <div style={{ height: `${h}%` }} className={`w-full rounded-t-md transition-all ${pt.sales > 0 ? 'bg-[#FFBE00] group-hover:bg-amber-600' : 'bg-slate-200'}`} />
                    <span className="text-[9px] text-slate-500 mt-1 truncate max-w-[32px]">{pt.date}</span>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Category-Wise & Brand-Wise Sales */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white p-5 rounded-2xl border border-slate-200 space-y-3">
              <h3 className="text-sm font-black text-slate-900">Category-Wise Sales</h3>
              <div className="space-y-2.5 text-xs">
                {(reports?.category_sales || []).length === 0 ? (
                  <p className="text-slate-400">No category sales in selected period.</p>
                ) : (
                  reports.category_sales.map((c, idx) => (
                    <div key={idx} className="flex items-center justify-between p-2.5 bg-slate-50 rounded-xl">
                      <div>
                        <p className="font-bold text-slate-900">{c.product__category__name}</p>
                        <p className="text-[11px] text-slate-500">{c.units_sold} units • {c.order_count} orders</p>
                      </div>
                      <span className="font-black text-slate-900">₹{Number(c.total_revenue).toLocaleString('en-IN')}</span>
                    </div>
                  ))
                )}
              </div>
            </div>

            <div className="bg-white p-5 rounded-2xl border border-slate-200 space-y-3">
              <h3 className="text-sm font-black text-slate-900 flex items-center gap-1.5"><Users className="w-4 h-4 text-[#B48200]" /> Top Customers</h3>
              <div className="space-y-2.5 text-xs">
                {(reports?.customer_sales || []).slice(0, 6).map((cust, idx) => (
                  <div key={idx} className="flex items-center justify-between p-2.5 bg-slate-50 rounded-xl">
                    <div>
                      <p className="font-bold text-slate-900">{cust.shipping_full_name || cust.user__username}</p>
                      <p className="text-[11px] text-slate-500">{cust.orders_count} orders • {cust.user__email}</p>
                    </div>
                    <span className="font-black text-slate-900">₹{Number(cust.total_spent).toLocaleString('en-IN')}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Product-Wise & Payment Reports */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white p-5 rounded-2xl border border-slate-200 space-y-3">
              <h3 className="text-sm font-black text-slate-900">Product-Wise Sales Performance</h3>
              <div className="overflow-x-auto max-h-72">
                <table className="w-full text-xs text-left">
                  <thead className="bg-slate-50 text-slate-500 uppercase">
                    <tr><th className="p-2">Product</th><th className="p-2">Units</th><th className="p-2 text-right">Revenue</th></tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {(reports?.product_sales || []).map((ps, idx) => (
                      <tr key={idx}>
                        <td className="p-2 font-semibold text-slate-800">{ps.product_name}</td>
                        <td className="p-2">{ps.units_sold}</td>
                        <td className="p-2 text-right font-black">₹{Number(ps.total_revenue).toLocaleString('en-IN')}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="bg-white p-5 rounded-2xl border border-slate-200 space-y-3">
              <h3 className="text-sm font-black text-slate-900">Payment &amp; GST Breakdown</h3>
              <div className="grid grid-cols-3 gap-2 text-xs">
                <div className="p-3 bg-slate-50 rounded-xl">
                  <span className="text-[10px] text-slate-500 uppercase font-bold">Total GST</span>
                  <p className="font-black text-slate-900">₹{Number(summary.total_gst || 0).toLocaleString('en-IN')}</p>
                </div>
                <div className="p-3 bg-slate-50 rounded-xl">
                  <span className="text-[10px] text-slate-500 uppercase font-bold">CGST+SGST</span>
                  <p className="font-black text-slate-900">₹{(Number(summary.total_cgst || 0) + Number(summary.total_sgst || 0)).toLocaleString('en-IN')}</p>
                </div>
                <div className="p-3 bg-slate-50 rounded-xl">
                  <span className="text-[10px] text-slate-500 uppercase font-bold">IGST</span>
                  <p className="font-black text-slate-900">₹{Number(summary.total_igst || 0).toLocaleString('en-IN')}</p>
                </div>
              </div>
              <div className="overflow-x-auto max-h-52">
                <table className="w-full text-xs text-left">
                  <thead className="bg-slate-50 text-slate-500 uppercase">
                    <tr><th className="p-2">Method</th><th className="p-2">Status</th><th className="p-2">Count</th><th className="p-2 text-right">Amount</th></tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {(reports?.payment_breakdown || []).map((pb, idx) => (
                      <tr key={idx}>
                        <td className="p-2 uppercase font-bold">{pb.method}</td>
                        <td className="p-2 capitalize">{pb.status}</td>
                        <td className="p-2">{pb.count}</td>
                        <td className="p-2 text-right font-black">₹{Number(pb.total_amount).toLocaleString('en-IN')}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  );
};

export default AdminAnalyticsSection;
