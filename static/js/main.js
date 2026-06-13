document.addEventListener('DOMContentLoaded', () => {
  // Constants & State
  let mappingsConfig = {};
  let currentFile = null;
  let useDefaultMock = false;
  let errorChart = null;
  let healthChart = null;

  // DOM Elements
  const dropzone = document.getElementById('dropzone');
  const fileInput = document.getElementById('fileInput');
  const useDefaultBtn = document.getElementById('useDefaultBtn');
  const activeFileDisplay = document.getElementById('activeFileDisplay');
  const activeFileName = document.getElementById('activeFileName');
  const activeFileSize = document.getElementById('activeFileSize');
  const runPipelineBtn = document.getElementById('runPipelineBtn');
  const resetBtn = document.getElementById('resetBtn');
  const mappingTableBody = document.getElementById('mappingTableBody');
  const saveMappingBtn = document.getElementById('saveMappingBtn');
  
  // Tabs & Views
  const tabButtons = document.querySelectorAll('.tab-btn');
  const tabContents = document.querySelectorAll('.tab-content');
  const emptyState = document.getElementById('emptyState');
  const loadingState = document.getElementById('loadingState');
  const diagnosticsTabBtn = document.getElementById('diagnosticsTabBtn');
  const logsTabBtn = document.getElementById('logsTabBtn');
  const exportTabBtn = document.getElementById('exportTabBtn');
  
  // Metrics DOM
  const metricSourceCount = document.getElementById('metricSourceCount');
  const metricValidCount = document.getElementById('metricValidCount');
  const metricQuarantineCount = document.getElementById('metricQuarantineCount');
  const metricSuccessRate = document.getElementById('metricSuccessRate');
  
  // Lists DOM
  const quarantineList = document.getElementById('quarantineList');
  const quarantineCountBadge = document.getElementById('quarantineCountBadge');
  const transformLogList = document.getElementById('transformLogList');
  
  // Drawer DOM
  const openBridgeBtn = document.getElementById('openBridgeBtn');
  const closeDrawerBtn = document.getElementById('closeDrawerBtn');
  const drawerOverlay = document.getElementById('drawerOverlay');
  const drawer = document.getElementById('drawer');

  // Stepper Elements
  const step1 = document.getElementById('step1');
  const step2 = document.getElementById('step2');
  const step3 = document.getElementById('step3');
  const step4 = document.getElementById('step4');

  // --- Initial Page Load ---
  fetchMappings();

  // --- Qualifications Drawer ---
  openBridgeBtn.addEventListener('click', () => {
    drawerOverlay.classList.add('open');
    drawer.classList.add('open');
  });

  const closeDrawer = () => {
    drawerOverlay.classList.remove('open');
    drawer.classList.remove('open');
  };

  closeDrawerBtn.addEventListener('click', closeDrawer);
  drawerOverlay.addEventListener('click', closeDrawer);

  // --- Ingestion File Handling ---
  dropzone.addEventListener('click', () => fileInput.click());

  dropzone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropzone.style.borderColor = 'var(--primary)';
    dropzone.style.background = 'rgba(14, 165, 233, 0.05)';
  });

  dropzone.addEventListener('dragleave', () => {
    dropzone.style.borderColor = 'var(--border-color)';
    dropzone.style.background = 'rgba(255, 255, 255, 0.01)';
  });

  dropzone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropzone.style.borderColor = 'var(--border-color)';
    dropzone.style.background = 'rgba(255, 255, 255, 0.01)';
    
    if (e.dataTransfer.files.length > 0) {
      handleSelectedFile(e.dataTransfer.files[0]);
    }
  });

  fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
      handleSelectedFile(e.target.files[0]);
    }
  });

  useDefaultBtn.addEventListener('click', () => {
    useDefaultMock = true;
    currentFile = null;
    
    activeFileName.textContent = 'legacy_employees.csv [Mock Scenario]';
    activeFileSize.textContent = 'Acquisition Roster Dataset';
    activeFileDisplay.style.display = 'flex';
    
    // Update controls
    runPipelineBtn.removeAttribute('disabled');
    resetBtn.removeAttribute('disabled');
    
    // Update Stepper
    step1.classList.add('completed');
    step2.classList.add('active');
    
    // Switch to Schema Tab automatically
    switchTab('schemaTab');
    
    // Notify
    showNotification('Success', 'Mock dataset loaded successfully.', 'success');
  });

  function handleSelectedFile(file) {
    const ext = file.name.split('.').pop().toLowerCase();
    if (ext !== 'csv' && ext !== 'xlsx' && ext !== 'xls') {
      showNotification('Error', 'Invalid file type. Please upload a CSV or Excel spreadsheet.', 'error');
      return;
    }
    
    currentFile = file;
    useDefaultMock = false;
    
    activeFileName.textContent = file.name;
    activeFileSize.textContent = formatBytes(file.size);
    activeFileDisplay.style.display = 'flex';
    
    // Update controls
    runPipelineBtn.removeAttribute('disabled');
    resetBtn.removeAttribute('disabled');
    
    // Update Stepper
    step1.classList.add('completed');
    step2.classList.add('active');
    
    // Switch to Schema Tab
    switchTab('schemaTab');
    
    showNotification('File Ingested', `Successfully uploaded ${file.name}`, 'success');
  }

  // --- Tab Navigation ---
  tabButtons.forEach(btn => {
    btn.addEventListener('click', () => {
      if (!btn.hasAttribute('disabled')) {
        const tabId = btn.getAttribute('data-tab');
        switchTab(tabId);
      }
    });
  });

  function switchTab(tabId) {
    tabButtons.forEach(btn => {
      if (btn.getAttribute('data-tab') === tabId) {
        btn.classList.add('active');
      } else {
        btn.classList.remove('active');
      }
    });
    
    tabContents.forEach(content => {
      if (content.id === tabId) {
        content.classList.add('active');
      } else {
        content.classList.remove('active');
      }
    });
  }

  // --- Fetch & Update Schema Configuration ---
  async function fetchMappings() {
    try {
      const response = await fetch('/api/config');
      mappingsConfig = await response.json();
      renderMappingsTable(mappingsConfig);
    } catch (err) {
      showNotification('Error', 'Failed to retrieve mapping configuration from server.', 'error');
    }
  }

  function renderMappingsTable(config) {
    mappingTableBody.innerHTML = '';
    const fieldMappings = config.field_mappings || {};
    
    // List of standard Workday EIB target fields
    const targetFieldsList = [
      "Employee_ID", "First_Name", "Last_Name", "Gender", "Birth_Date", 
      "Hire_Date", "Email_Address", "Phone_Number", "Country_Code", 
      "Organization_ID", "Job_Profile", "Base_Salary", "Currency", "Frequency"
    ];

    Object.entries(fieldMappings).forEach(([legacyCol, targetCol]) => {
      const row = document.createElement('tr');
      
      // Source cell
      const sourceTd = document.createElement('td');
      sourceTd.innerHTML = `<span class="source-field-tag">${legacyCol}</span>`;
      
      // Target cell (Dropdown select)
      const targetTd = document.createElement('td');
      const select = document.createElement('select');
      select.className = 'mapping-select';
      select.dataset.source = legacyCol;
      
      targetFieldsList.forEach(field => {
        const option = document.createElement('option');
        option.value = field;
        option.textContent = field;
        if (field === targetCol) option.selected = true;
        select.appendChild(option);
      });
      
      targetTd.appendChild(select);
      
      // Status cell
      const statusTd = document.createElement('td');
      let statusHtml = '';
      if (config.validation_rules?.required_fields?.includes(targetCol)) {
        statusHtml = `<span style="color:var(--primary); font-weight:600;"><i class="fa-solid fa-circle-exclamation"></i> Required Field</span>`;
      } else {
        statusHtml = `<span style="color:var(--text-muted);"><i class="fa-solid fa-circle-dot"></i> Optional</span>`;
      }
      statusTd.innerHTML = statusHtml;
      
      row.appendChild(sourceTd);
      row.appendChild(targetTd);
      row.appendChild(statusTd);
      
      mappingTableBody.appendChild(row);
    });
  }

  saveMappingBtn.addEventListener('click', async () => {
    const selects = document.querySelectorAll('.mapping-select');
    const updatedMappings = { ...mappingsConfig.field_mappings };
    
    selects.forEach(select => {
      const sourceCol = select.dataset.source;
      updatedMappings[sourceCol] = select.value;
    });
    
    mappingsConfig.field_mappings = updatedMappings;
    
    try {
      const response = await fetch('/api/config', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(mappingsConfig)
      });
      
      const result = await response.json();
      if (result.status === 'success') {
        showNotification('Success', 'Schema mapping configuration saved.', 'success');
        fetchMappings(); // Reload
      } else {
        showNotification('Error', result.error || 'Failed to save config', 'error');
      }
    } catch (err) {
      showNotification('Error', 'Communication failure with Server API', 'error');
    }
  });

  // --- Run Data Migration Pipeline ---
  runPipelineBtn.addEventListener('click', async () => {
    // Disable run button, update UI for active processing
    runPipelineBtn.setAttribute('disabled', 'true');
    useDefaultBtn.setAttribute('disabled', 'true');
    
    // Switch tabs to show processing loader
    emptyState.classList.remove('active');
    switchTab('loadingState');
    
    // Update Stepper
    step2.classList.add('completed');
    step3.classList.add('active');
    
    const formData = new FormData();
    if (useDefaultMock) {
      formData.append('use_default', 'true');
    } else {
      formData.append('file', currentFile);
      formData.append('use_default', 'false');
    }
    
    try {
      const response = await fetch('/api/upload', {
        method: 'POST',
        body: formData
      });
      
      const result = await response.json();
      
      if (result.status === 'success') {
        // Success execution
        const summary = result.summary;
        
        // Populate stats metrics
        metricSourceCount.textContent = summary.reconciliation_counts.source_record_count;
        metricValidCount.textContent = summary.reconciliation_counts.target_record_count;
        metricQuarantineCount.textContent = summary.reconciliation_counts.quarantine_record_count;
        metricSuccessRate.textContent = `${summary.reconciliation_counts.success_rate_percentage}%`;
        
        // Enable sub-tabs
        diagnosticsTabBtn.removeAttribute('disabled');
        logsTabBtn.removeAttribute('disabled');
        exportTabBtn.removeAttribute('disabled');
        
        // Render detailed lists
        renderQuarantineList(summary.quarantine_audit_trail);
        renderTransformationLogs(summary.transformation_audit_trail);
        
        // Render charts
        renderCharts(summary);
        
        // Update Stepper to finish
        step3.classList.add('completed');
        step4.classList.add('active');
        step4.classList.add('completed');
        
        // Switch view to diagnostics
        switchTab('diagnosticsTab');
        showNotification('Migration Finished', 'Data successfully validated & mapped. EIB generated.', 'success');
      } else {
        // Error execution
        switchTab('schemaTab');
        showNotification('Pipeline Failure', result.error || 'Check server logs.', 'error');
        runPipelineBtn.removeAttribute('disabled');
        useDefaultBtn.removeAttribute('disabled');
      }
      
    } catch (err) {
      switchTab('schemaTab');
      showNotification('Network Failure', 'An error occurred while communicating with the pipeline server.', 'error');
      runPipelineBtn.removeAttribute('disabled');
      useDefaultBtn.removeAttribute('disabled');
    }
  });

  // --- Reset Pipeline State ---
  resetBtn.addEventListener('click', () => {
    currentFile = null;
    useDefaultMock = false;
    
    activeFileDisplay.style.display = 'none';
    runPipelineBtn.setAttribute('disabled', 'true');
    resetBtn.setAttribute('disabled', 'true');
    
    // Disable tabs
    diagnosticsTabBtn.setAttribute('disabled', 'true');
    logsTabBtn.setAttribute('disabled', 'true');
    exportTabBtn.setAttribute('disabled', 'true');
    
    // Reset metrics
    metricSourceCount.textContent = '-';
    metricValidCount.textContent = '-';
    metricQuarantineCount.textContent = '-';
    metricSuccessRate.textContent = '-';
    
    // Reset stepper
    step1.classList.remove('completed');
    step2.classList.remove('active', 'completed');
    step3.classList.remove('active', 'completed');
    step4.classList.remove('active', 'completed');
    step1.classList.add('active');
    
    // Switch to empty view
    switchTab('emptyState');
    
    // Enable ingestion controls
    useDefaultBtn.removeAttribute('disabled');
    
    // Clear charts if any
    if (errorChart) errorChart.destroy();
    if (healthChart) healthChart.destroy();
    
    showNotification('Reset', 'Pipeline state cleared.', 'success');
  });

  // --- Rendering UI Helpers ---
  function renderQuarantineList(quarantines) {
    quarantineList.innerHTML = '';
    quarantineCountBadge.textContent = quarantines.length;
    
    if (quarantines.length === 0) {
      quarantineList.innerHTML = `
        <div style="text-align:center; padding: 20px; color:var(--success);">
          <i class="fa-solid fa-circle-check" style="font-size:2rem; margin-bottom:10px;"></i>
          <p>Zero records quarantined! 100% data compliance.</p>
        </div>`;
      return;
    }
    
    quarantines.forEach(item => {
      const qItem = document.createElement('div');
      qItem.className = 'quarantine-item';
      
      const errorTagsHtml = item.errors.map(err => `<span class="q-error-tag">${err}</span>`).join('');
      
      qItem.innerHTML = `
        <div class="quarantine-item-header">
          <span class="q-id"><i class="fa-solid fa-triangle-exclamation"></i> ID: ${item.emp_id}</span>
          <span class="q-name">${item.name}</span>
        </div>
        <div class="q-errors-container">
          ${errorTagsHtml}
        </div>
        <div class="q-details">${JSON.stringify(item.raw_data, null, 2)}</div>
      `;
      
      quarantineList.appendChild(qItem);
    });
  }

  function renderTransformationLogs(logs) {
    transformLogList.innerHTML = '';
    
    if (logs.length === 0) {
      transformLogList.innerHTML = `
        <div style="text-align:center; padding: 20px; color:var(--text-muted);">
          <p>No automatic data conversions were required for this run.</p>
        </div>`;
      return;
    }
    
    logs.forEach(log => {
      const logItem = document.createElement('div');
      logItem.className = 'transform-log-item';
      
      logItem.innerHTML = `
        <div>
          <span class="t-emp-info">[${log.emp_id}]</span>
          <span class="t-field-desc">${log.field}</span>
          <span class="t-reason">(${log.reason})</span>
        </div>
        <div class="t-conversion">
          <span class="t-from">${log.original_value}</span>
          <span class="t-arrow">&rarr;</span>
          <span class="t-to">${log.transformed_value}</span>
        </div>
      `;
      
      transformLogList.appendChild(logItem);
    });
  }

  // --- Chart.js Rendering ---
  function renderCharts(summary) {
    // Clear old charts if existing
    if (errorChart) errorChart.destroy();
    if (healthChart) healthChart.destroy();
    
    const errorsData = summary.data_quality_metrics.error_categories_distribution || {};
    const errorLabels = Object.keys(errorsData);
    const errorValues = Object.values(errorsData);
    
    // 1. Error categories bar chart
    const errorCtx = document.getElementById('errorDistributionChart').getContext('2d');
    
    if (errorLabels.length > 0) {
      errorChart = new Chart(errorCtx, {
        type: 'bar',
        data: {
          labels: errorLabels,
          datasets: [{
            label: 'Error Frequencies',
            data: errorValues,
            backgroundColor: 'rgba(244, 63, 94, 0.65)',
            borderColor: 'rgba(244, 63, 94, 1)',
            borderWidth: 1.5,
            borderRadius: 6
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false }
          },
          scales: {
            x: {
              grid: { display: false },
              ticks: { color: '#94a3b8', font: { family: 'Plus Jakarta Sans', size: 10 } }
            },
            y: {
              grid: { color: 'rgba(255, 255, 255, 0.05)' },
              ticks: { precision: 0, color: '#94a3b8', font: { family: 'Plus Jakarta Sans', size: 10 } }
            }
          }
        }
      });
    } else {
      // Draw success canvas text
      const ctx = errorCtx;
      ctx.clearRect(0,0,300,300);
      ctx.fillStyle = '#22c55e';
      ctx.font = '16px Outfit';
      ctx.textAlign = 'center';
      ctx.fillText('All pre-load checks passed!', 150, 100);
    }
    
    // 2. Health score doughnut progress bar
    const healthCtx = document.getElementById('healthRadialChart').getContext('2d');
    const healthScore = summary.reconciliation_counts.success_rate_percentage;
    const remainingScore = 100 - healthScore;
    
    healthChart = new Chart(healthCtx, {
      type: 'doughnut',
      data: {
        labels: ['Data Integrity Score', 'Quarantined Rate'],
        datasets: [{
          data: [healthScore, remainingScore],
          backgroundColor: [
            healthScore >= 80 ? 'rgba(16, 185, 129, 0.7)' : 'rgba(245, 158, 11, 0.7)',
            'rgba(255, 255, 255, 0.03)'
          ],
          borderColor: [
            healthScore >= 80 ? 'rgba(16, 185, 129, 1)' : 'rgba(245, 158, 11, 1)',
            'rgba(255, 255, 255, 0.05)'
          ],
          borderWidth: 2,
          cutout: '80%'
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: { enabled: true }
        }
      }
    });
  }

  // --- Utilities ---
  function showNotification(title, message, type) {
    // Elegant floating system alerts
    const toast = document.createElement('div');
    toast.style.position = 'fixed';
    toast.style.bottom = '20px';
    toast.style.right = '20px';
    toast.style.zIndex = '999';
    toast.style.background = 'rgba(20, 27, 45, 0.95)';
    toast.style.backdropFilter = 'blur(10px)';
    
    let borderClr = 'var(--border-color)';
    let icon = '<i class="fa-solid fa-info-circle"></i>';
    if (type === 'success') {
      borderClr = 'var(--success)';
      icon = '<i class="fa-solid fa-circle-check" style="color:var(--success);"></i>';
    } else if (type === 'error') {
      borderClr = 'var(--error)';
      icon = '<i class="fa-solid fa-triangle-exclamation" style="color:var(--error);"></i>';
    }
    
    toast.style.borderLeft = `4px solid ${borderClr}`;
    toast.style.borderRadius = '8px';
    toast.style.padding = '15px 20px';
    toast.style.boxShadow = '0 10px 15px -3px rgba(0, 0, 0, 0.3)';
    toast.style.color = '#fff';
    toast.style.display = 'flex';
    toast.style.alignItems = 'center';
    toast.style.gap = '12px';
    toast.style.width = '350px';
    toast.style.animation = 'slideIn 0.3s ease';
    
    toast.innerHTML = `
      <div style="font-size:1.5rem;">${icon}</div>
      <div style="flex-grow:1;">
        <h4 style="font-family:'Outfit'; font-size:0.9rem; font-weight:700;">${title}</h4>
        <p style="font-size:0.78rem; color:var(--text-secondary); margin-top:2px;">${message}</p>
      </div>
    `;
    
    document.body.appendChild(toast);
    
    setTimeout(() => {
      toast.style.animation = 'slideOut 0.3s ease';
      setTimeout(() => toast.remove(), 300);
    }, 4000);
  }

  function formatBytes(bytes, decimals = 2) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const dm = decimals < 0 ? 0 : decimals;
    const sizes = ['Bytes', 'KB', 'MB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
  }
});

// Toast CSS Animations added dynamically
const styleSheet = document.createElement("style");
styleSheet.innerText = `
  @keyframes slideIn {
    from { transform: translateX(120%); }
    to { transform: translateX(0); }
  }
  @keyframes slideOut {
    from { transform: translateX(0); }
    to { transform: translateX(120%); }
  }
`;
document.head.appendChild(styleSheet);
