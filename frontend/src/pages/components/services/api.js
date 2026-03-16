/**
 * Finance Tracker API Service
 * Ready for React/Vue Dashboard Integration with Charts
 * 
 * This service provides methods to fetch data from the Flask backend
 * and format it for use with chart libraries like Chart.js, Recharts, or Vue Chart
 */

const API_BASE_URL = 'http://127.0.0.1:5000';

// Store JWT token
let authToken = localStorage.getItem('access_token');

// ==================== AUTH API ====================

/**
 * Login user and store token
 */
export const login = async (email, password) => {
  const response = await fetch(`${API_BASE_URL}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password })
  });
  
  const data = await response.json();
  
  if (response.ok) {
    authToken = data.access_token;
    localStorage.setItem('access_token', data.access_token);
  }
  
  return data;
};

/**
 * Register new user
 */
export const register = async (name, email, password) => {
  const response = await fetch(`${API_BASE_URL}/auth/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name, email, password })
  });
  
  return response.json();
};

/**
 * Logout user
 */
export const logout = () => {
  authToken = null;
  localStorage.removeItem('access_token');
};

// ==================== DASHBOARD API ====================

/**
 * Get dashboard statistics with chart-ready data
 * Returns comprehensive JSON for React/Vue charts
 */
export const getDashboardStats = async () => {
  const response = await fetch(`${API_BASE_URL}/dashboard/stats`, {
    headers: {
      'Authorization': `Bearer ${authToken}`,
      'Content-Type': 'application/json'
    }
  });
  
  if (!response.ok) {
    throw new Error('Failed to fetch dashboard stats');
  }
  
  return response.json();
};

/**
 * Predict transaction category using AI
 */
export const predictCategory = async (description) => {
  const response = await fetch(`${API_BASE_URL}/dashboard/predict-category`, {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${authToken}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ description })
  });
  
  return response.json();
};

// ==================== TRANSACTIONS API ====================

/**
 * Get all transactions
 */
export const getTransactions = async () => {
  const response = await fetch(`${API_BASE_URL}/transactions/`, {
    headers: {
      'Authorization': `Bearer ${authToken}`,
      'Content-Type': 'application/json'
    }
  });
  
  return response.json();
};

/**
 * Add new transaction
 */
export const addTransaction = async (transactionData) => {
  const response = await fetch(`${API_BASE_URL}/transactions/`, {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${authToken}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(transactionData)
  });
  
  return response.json();
};

/**
 * Delete transaction
 */
export const deleteTransaction = async (id) => {
  const response = await fetch(`${API_BASE_URL}/transactions/${id}`, {
    method: 'DELETE',
    headers: {
      'Authorization': `Bearer ${authToken}`,
      'Content-Type': 'application/json'
    }
  });
  
  return response.json();
};

// ==================== CHART DATA FORMATTING ====================

/**
 * Format dashboard data for Chart.js
 * Use with: https://www.chartjs.org/
 */
export const formatForChartJS = (dashboardData) => {
  const { expenses_chart, income_chart, monthly_trend_chart, daily_spending_chart } = dashboardData;
  
  return {
    // Pie Chart - Expenses by Category
    expensesPieChart: {
      type: 'pie',
      data: {
        labels: expenses_chart.labels,
        datasets: expenses_chart.datasets
      },
      options: {
        responsive: true,
        plugins: {
          legend: { position: 'bottom' },
          title: { display: true, text: 'Expenses by Category' }
        }
      }
    },
    
    // Doughnut Chart - Income by Category
    incomeDoughnutChart: {
      type: 'doughnut',
      data: {
        labels: income_chart.labels,
        datasets: income_chart.datasets
      },
      options: {
        responsive: true,
        plugins: {
          legend: { position: 'bottom' },
          title: { display: true, text: 'Income by Category' }
        }
      }
    },
    
    // Line Chart - Monthly Trends
    monthlyTrendLineChart: {
      type: 'line',
      data: {
        labels: monthly_trend_chart.labels,
        datasets: monthly_trend_chart.datasets
      },
      options: {
        responsive: true,
        plugins: {
          legend: { position: 'bottom' },
          title: { display: true, text: 'Monthly Income vs Expenses' }
        },
        scales: {
          y: { beginAtZero: true }
        }
      }
    },
    
    // Bar Chart - Daily Spending
    dailySpendingBarChart: {
      type: 'bar',
      data: {
        labels: daily_spending_chart.labels,
        datasets: daily_spending_chart.datasets
      },
      options: {
        responsive: true,
        plugins: {
          legend: { display: false },
          title: { display: true, text: 'Daily Spending (Last 7 Days)' }
        }
      }
    }
  };
};

/**
 * Format dashboard data for Recharts (React)
 * Use with: https://recharts.org/
 */
export const formatForRecharts = (dashboardData) => {
  const { summary, expenses_chart, income_chart, monthly_trend_chart, daily_spending_chart, budget_status } = dashboardData;
  
  return {
    // Summary stats
    summary,
    
    // Pie Chart Data
    expensePieData: expenses_chart.labels.map((label, index) => ({
      name: label,
      value: expenses_chart.datasets[0].data[index],
      color: expenses_chart.datasets[0].backgroundColor[index]
    })),
    
    incomePieData: income_chart.labels.map((label, index) => ({
      name: label,
      value: income_chart.datasets[0].data[index],
      color: income_chart.datasets[0].backgroundColor[index]
    })),
    
    // Line Chart Data - Monthly Trends
    monthlyTrendData: monthly_trend_chart.labels.map((month, index) => ({
      month,
      income: monthly_trend_chart.datasets[0].data[index],
      expense: monthly_trend_chart.datasets[1].data[index]
    })),
    
    // Bar Chart Data - Daily Spending
    dailySpendingData: daily_spending_chart.labels.map((day, index) => ({
      day,
      amount: daily_spending_chart.datasets[0].data[index]
    })),
    
    // Budget Progress
    budgetData: [
      { name: 'Spent', value: budget_status.spent, color: '#FF6384' },
      { name: 'Remaining', value: budget_status.remaining, color: '#4BC0C0' }
    ],
    budgetPercentage: budget_status.percentage_used
  };
};

/**
 * Format dashboard data for Vue Chart.js (Vue 3)
 * Use with: https://vue-chartjs.org/
 */
export const formatForVueChartJS = (dashboardData) => {
  const { expenses_chart, income_chart, monthly_trend_chart, daily_spending_chart } = dashboardData;
  
  return {
    // Expenses Pie Chart
    expenseChartData: {
      labels: expenses_chart.labels,
      datasets: [{
        backgroundColor: expenses_chart.datasets[0].backgroundColor,
        data: expenses_chart.datasets[0].data
      }]
    },
    
    // Income Doughnut Chart
    incomeChartData: {
      labels: income_chart.labels,
      datasets: [{
        backgroundColor: income_chart.datasets[0].backgroundColor,
        data: income_chart.datasets[0].data
      }]
    },
    
    // Monthly Trend Line Chart
    trendChartData: {
      labels: monthly_trend_chart.labels,
      datasets: [
        {
          label: 'Income',
          backgroundColor: 'rgba(75, 192, 192, 0.2)',
          borderColor: '#4BC0C0',
          data: monthly_trend_chart.datasets[0].data
        },
        {
          label: 'Expenses',
          backgroundColor: 'rgba(255, 99, 132, 0.2)',
          borderColor: '#FF6384',
          data: monthly_trend_chart.datasets[1].data
        }
      ]
    },
    
    // Daily Spending Bar Chart
    dailyChartData: {
      labels: daily_spending_chart.labels,
      datasets: [{
        backgroundColor: '#36A2EB',
        data: daily_spending_chart.datasets[0].data
      }]
    }
  };
};

// ==================== EXAMPLE REACT COMPONENT ====================

/**
 * Example React Component using this API
 * 
 * import { getDashboardStats, formatForRecharts } from './services/api';
 * 
 * function Dashboard() {
 *   const [data, setData] = useState(null);
 * 
 *   useEffect(() => {
 *     getDashboardStats().then(dashboardData => {
 *       const chartData = formatForRecharts(dashboardData);
 *       setData(chartData);
 *     });
 *   }, []);
 * 
 *   if (!data) return <div>Loading...</div>;
 * 
 *   return (
 *     <div>
 *       <h1>Balance: ${data.summary.balance}</h1>
 *       <PieChart data={data.expensePieData} />
 *       <LineChart data={data.monthlyTrendData} />
 *       <BarChart data={data.dailySpendingData} />
 *     </div>
 *   );
 * }
 */

// ==================== EXAMPLE VUE COMPONENT ====================

/**
 * Example Vue 3 Component using this API
 * 
 * <template>
 *   <div>
 *     <h1>Balance: {{ summary.balance }}</h1>
 *     <Pie :data="expenseChartData" />
 *     <Line :data="trendChartData" />
 *     <Bar :data="dailyChartData" />
 *   </div>
 * </template>
 * 
 * <script setup>
 * import { ref, onMounted } from 'vue';
 * import { getDashboardStats, formatForVueChartJS } from './services/api';
 * 
 * const summary = ref({});
 * const expenseChartData = ref({});
 * const trendChartData = ref({});
 * const dailyChartData = ref({});
 * 
 * onMounted(async () => {
 *   const dashboardData = await getDashboardStats();
 *   const chartData = formatForVueChartJS(dashboardData);
 *   
 *   summary.value = dashboardData.summary;
 *   expenseChartData.value = chartData.expenseChartData;
 *   trendChartData.value = chartData.trendChartData;
 *   dailyChartData.value = chartData.dailyChartData;
 * });
 * </script>
 */

export default {
  login,
  register,
  logout,
  getDashboardStats,
  predictCategory,
  getTransactions,
  addTransaction,
  deleteTransaction,
  formatForChartJS,
  formatForRecharts,
  formatForVueChartJS
};
