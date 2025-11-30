/**
 * SAFE API Client
 * Connects to safe-engine backend at localhost:8000
 * Matches SAFE API SPECIFICATION v1.0
 */

const API_BASE = 'http://localhost:8000';

class SAFEApiClient {
  constructor(baseUrl = API_BASE) {
    this.baseUrl = baseUrl;
    this.token = null;
    this.tenantId = null;
  }

  setToken(token) {
    this.token = token;
  }

  setTenantId(tenantId) {
    this.tenantId = tenantId;
  }

  async request(endpoint, options = {}) {
    const url = `${this.baseUrl}${endpoint}`;
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers,
    };

    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }

    if (this.tenantId) {
      headers['X-Tenant-ID'] = this.tenantId;
    }

    try {
      const response = await fetch(url, {
        ...options,
        headers,
      });

      if (!response.ok) {
        const error = await response.json().catch(() => ({ detail: 'Request failed' }));
        throw new Error(error.detail || `HTTP ${response.status}`);
      }

      return response.json();
    } catch (err) {
      // Handle network errors gracefully
      if (err.name === 'TypeError' && err.message.includes('fetch')) {
        throw new Error('Network error - API unavailable');
      }
      throw err;
    }
  }

  // ===========================================================================
  // SECTION 1: SIGNALS API
  // ===========================================================================

  async getSignals(limit = 50, offset = 0, filters = {}) {
    const params = new URLSearchParams({ limit, offset, ...filters });
    return this.request(`/api/v1/signals?${params}`);
  }

  async getSignal(signalId) {
    return this.request(`/api/v1/signals/${signalId}`);
  }

  async createSignal(content, sourceChannel, metadata = {}) {
    return this.request('/api/v1/signals', {
      method: 'POST',
      body: JSON.stringify({
        content,
        source_channel: sourceChannel,
        source_metadata: metadata,
      }),
    });
  }

  async getSignalClassifications(signalId) {
    return this.request(`/api/v1/signals/${signalId}/classifications`);
  }

  // ===========================================================================
  // SECTION 2: SYSTEMS INVENTORY API
  // ===========================================================================

  async getSystems(limit = 50, offset = 0, filters = {}) {
    const params = new URLSearchParams({ limit, offset, ...filters });
    return this.request(`/api/v1/systems?${params}`);
  }

  async getSystem(systemId) {
    return this.request(`/api/v1/systems/${systemId}`);
  }

  async getSystemInteractions(systemId) {
    return this.request(`/api/v1/systems/${systemId}/interactions`);
  }

  async createSystem(data) {
    return this.request('/api/v1/systems', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getSystemTypes() {
    return this.request('/api/v1/systems/types');
  }

  // ===========================================================================
  // SECTION 3: TTPs API
  // ===========================================================================

  async getTTPs(limit = 50, offset = 0, filters = {}) {
    const params = new URLSearchParams({ limit, offset, ...filters });
    return this.request(`/api/v1/ttps?${params}`);
  }

  async getTTP(ttpId) {
    return this.request(`/api/v1/ttps/${ttpId}`);
  }

  async getTTPsByCategory(category) {
    return this.request(`/api/v1/ttps/category/${category}`);
  }

  async getTTPsByMechanism(mechanism) {
    return this.request(`/api/v1/ttps/mechanism/${mechanism}`);
  }

  async getTTPRegistry() {
    return this.request('/api/v1/ttps/registry');
  }

  async createTTP(data) {
    return this.request('/api/v1/ttps', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  // ===========================================================================
  // SECTION 4: PATTERNS API
  // ===========================================================================

  async getPatterns(limit = 50, offset = 0, filters = {}) {
    const params = new URLSearchParams({ limit, offset, ...filters });
    return this.request(`/api/v1/patterns?${params}`);
  }

  async getPattern(patternId) {
    return this.request(`/api/v1/patterns/${patternId}`);
  }

  async getPatternsByType(patternType) {
    return this.request(`/api/v1/patterns/type/${patternType}`);
  }

  async getPatternsByMaturity(maturity) {
    return this.request(`/api/v1/patterns/maturity/${maturity}`);
  }

  async getPatternSignals(patternId) {
    return this.request(`/api/v1/patterns/${patternId}/signals`);
  }

  async createPattern(data) {
    return this.request('/api/v1/patterns', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  // ===========================================================================
  // SECTION 5: SILO DASHBOARDS API
  // ===========================================================================

  async getSiloData(siloCode) {
    return this.request(`/api/v1/silos/${siloCode}`);
  }

  async getSiloSignals(siloCode, limit = 50, offset = 0) {
    const params = new URLSearchParams({ limit, offset });
    return this.request(`/api/v1/silos/${siloCode}/signals?${params}`);
  }

  async getSiloStats(siloCode) {
    return this.request(`/api/v1/silos/${siloCode}/stats`);
  }

  async getSiloContradictions(siloCode) {
    return this.request(`/api/v1/silos/${siloCode}/contradictions`);
  }

  async getAllSilosOverview() {
    return this.request('/api/v1/silos');
  }

  // ===========================================================================
  // SECTION 6: FUSION INTELLIGENCE API
  // ===========================================================================

  async getFusionStates(limit = 50, offset = 0) {
    const params = new URLSearchParams({ limit, offset });
    return this.request(`/api/v1/fusion?${params}`);
  }

  async getFusionState(fusionId) {
    return this.request(`/api/v1/fusion/${fusionId}`);
  }

  async getPatternEligibleSignals(limit = 50) {
    return this.request(`/api/v1/fusion/eligible?limit=${limit}`);
  }

  async getConvergenceMatrix() {
    return this.request('/api/v1/fusion/convergence');
  }

  async getContradictions(limit = 50) {
    return this.request(`/api/v1/fusion/contradictions?limit=${limit}`);
  }

  async getSiloGaps() {
    return this.request('/api/v1/fusion/gaps');
  }

  // ===========================================================================
  // SECTION 7: RISK GEOMETRY API
  // ===========================================================================

  async getRiskConfigurations(limit = 50) {
    return this.request(`/api/v1/risk/configurations?limit=${limit}`);
  }

  async getRiskConfiguration(configId) {
    return this.request(`/api/v1/risk/configurations/${configId}`);
  }

  async getLethalityMarkers() {
    return this.request('/api/v1/risk/lethality-markers');
  }

  async scanForLethality(content, siloId = null) {
    const body = { content };
    if (siloId) body.silo_id = siloId;
    return this.request('/api/v1/risk/scan', {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  async analyzeRiskConfiguration(signalId, signalContent, fusionData = {}) {
    return this.request('/api/v1/risk/analyze', {
      method: 'POST',
      body: JSON.stringify({
        signal_id: signalId,
        signal_content: signalContent,
        fusion_data: fusionData,
      }),
    });
  }

  async getRiskCategories() {
    return this.request('/api/v1/risk/categories');
  }

  async checkDrift(data, context = '') {
    return this.request('/api/v1/risk/drift/check', {
      method: 'POST',
      body: JSON.stringify({ data, context }),
    });
  }

  async getDriftAlerts(limit = 50) {
    return this.request(`/api/v1/risk/drift/alerts?limit=${limit}`);
  }

  async getOutputRoles() {
    return this.request('/api/v1/risk/output/roles');
  }

  async generateOutput(patternData, riskConfig = null, fusionData = null, role = null, userContext = null) {
    return this.request('/api/v1/risk/output/generate', {
      method: 'POST',
      body: JSON.stringify({
        pattern_data: patternData,
        risk_config: riskConfig,
        fusion_data: fusionData,
        role,
        user_context: userContext,
      }),
    });
  }

  // ===========================================================================
  // SECTION 8: UPLOAD & INGESTION API
  // ===========================================================================

  async processPipeline(content, sourceChannel, metadata = {}) {
    return this.request('/api/v1/pipeline/process', {
      method: 'POST',
      body: JSON.stringify({
        signal_id: `sig-${Date.now()}`,
        content,
        source_channel: sourceChannel,
        ...metadata,
      }),
    });
  }

  async classifySignal(signalId, content) {
    return this.request('/api/v1/pipeline/classify', {
      method: 'POST',
      body: JSON.stringify({ signal_id: signalId, content }),
    });
  }

  async fuseSignal(signalId, content) {
    return this.request('/api/v1/pipeline/fuse', {
      method: 'POST',
      body: JSON.stringify({ signal_id: signalId, content }),
    });
  }

  async uploadFile(file, intelType = 'research', metadata = {}) {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('intel_type', intelType);
    if (metadata.doc_type) formData.append('doc_type', metadata.doc_type);
    if (metadata.jurisdiction) formData.append('jurisdiction', metadata.jurisdiction);
    if (metadata.source_org) formData.append('source_org', metadata.source_org);

    const url = `${this.baseUrl}/api/v1/ingest/upload`;
    const headers = {};
    if (this.token) headers['Authorization'] = `Bearer ${this.token}`;
    if (this.tenantId) headers['X-Tenant-ID'] = this.tenantId;

    const response = await fetch(url, {
      method: 'POST',
      headers,
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Upload failed' }));
      throw new Error(error.detail || `HTTP ${response.status}`);
    }

    return response.json();
  }

  // ===========================================================================
  // SEARCH API
  // ===========================================================================

  async searchSignals(params = {}) {
    const queryParams = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== '') queryParams.append(k, v);
    });
    return this.request(`/api/v1/search/signals?${queryParams}`);
  }

  async searchPatterns(params = {}) {
    const queryParams = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== '') queryParams.append(k, v);
    });
    return this.request(`/api/v1/search/patterns?${queryParams}`);
  }

  async searchDocuments(params = {}) {
    const queryParams = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== '') queryParams.append(k, v);
    });
    return this.request(`/api/v1/search/documents?${queryParams}`);
  }

  async searchTTPs(params = {}) {
    const queryParams = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== '') queryParams.append(k, v);
    });
    return this.request(`/api/v1/search/ttps?${queryParams}`);
  }

  // ===========================================================================
  // DOCUMENT API
  // ===========================================================================

  async getDocument(docId) {
    return this.request(`/api/v1/ingest/documents/${docId}`);
  }

  async getDocumentStatus(docId) {
    return this.request(`/api/v1/ingest/documents/${docId}/status`);
  }

  async getDocuments(limit = 50, offset = 0) {
    return this.request(`/api/v1/ingest/documents?limit=${limit}&offset=${offset}`);
  }

  // ===========================================================================
  // SNAPSHOT API
  // ===========================================================================

  async createSnapshot(docId, outputType = 'intelligence_package', audienceType = 'practitioner', description = null) {
    return this.request(`/documents/${docId}/snapshots`, {
      method: 'POST',
      body: JSON.stringify({
        output_type: outputType,
        audience_type: audienceType,
        description,
      }),
    });
  }

  async getSnapshots(docId) {
    return this.request(`/documents/${docId}/snapshots`);
  }

  async getSnapshot(docId, snapshotId) {
    return this.request(`/documents/${docId}/snapshots/${snapshotId}`);
  }

  async verifySnapshot(docId, snapshotId) {
    return this.request(`/documents/${docId}/snapshots/${snapshotId}/verify`);
  }

  // ===========================================================================
  // PROVENANCE API
  // ===========================================================================

  async getSignalProvenance(signalId) {
    return this.request(`/api/v1/signals/${signalId}/provenance`);
  }

  async getTTPProvenance(signalId) {
    return this.request(`/api/v1/signals/${signalId}/ttp-provenance`);
  }

  async batchUpload(contents, sourceChannel = 'batch_upload') {
    return this.request('/api/v1/upload/batch', {
      method: 'POST',
      body: JSON.stringify({ contents, source_channel: sourceChannel }),
    });
  }

  // ===========================================================================
  // SECTION 9: DATA SOURCES API
  // ===========================================================================

  async getSources() {
    return this.request('/api/v1/sources');
  }

  async getSource(sourceId) {
    return this.request(`/api/v1/sources/${sourceId}`);
  }

  async createSource(data) {
    return this.request('/api/v1/sources', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async syncSource(sourceId) {
    return this.request(`/api/v1/sources/${sourceId}/sync`, {
      method: 'POST',
    });
  }

  async deleteSource(sourceId) {
    return this.request(`/api/v1/sources/${sourceId}`, {
      method: 'DELETE',
    });
  }

  // ===========================================================================
  // SECTION 10: QUARANTINE & SANDBOX API
  // ===========================================================================

  async getQuarantinedItems(limit = 50, threatLevel = null) {
    const params = new URLSearchParams({ limit });
    if (threatLevel) params.append('threat_level', threatLevel);
    return this.request(`/api/v1/quarantine?${params}`);
  }

  async getQuarantinedItem(itemId) {
    return this.request(`/api/v1/quarantine/${itemId}`);
  }

  async approveQuarantinedItem(itemId) {
    return this.request(`/api/v1/quarantine/${itemId}/approve`, {
      method: 'POST',
    });
  }

  async rejectQuarantinedItem(itemId) {
    return this.request(`/api/v1/quarantine/${itemId}/reject`, {
      method: 'POST',
    });
  }

  async scanContent(content, source = 'manual') {
    return this.request('/api/v1/quarantine/scan', {
      method: 'POST',
      body: JSON.stringify({ content, source }),
    });
  }

  // ===========================================================================
  // SECTION 11: CONSTITUTION & DOCUMENTATION API
  // ===========================================================================

  async getConstitutionalStatus() {
    return this.request('/api/v1/constitution/status');
  }

  async getConstitutionalArticles() {
    return this.request('/api/v1/constitution/articles');
  }

  async getConstitutionalArticle(articleId) {
    return this.request(`/api/v1/constitution/articles/${articleId}`);
  }

  async getConstitutionalViolations(limit = 50) {
    return this.request(`/api/v1/constitution/violations?limit=${limit}`);
  }

  async getWeightingModes() {
    return this.request('/api/v1/constitution/weighting-modes');
  }

  async getModuleInfo(moduleId) {
    return this.request(`/api/v1/constitution/modules/${moduleId}`);
  }

  // ===========================================================================
  // GENERAL ENDPOINTS
  // ===========================================================================

  async health() {
    return this.request('/');
  }

  async getStats() {
    return this.request('/api/v1/stats');
  }

  // ===========================================================================
  // LEGACY COMPATIBILITY (maps old calls to new endpoints)
  // ===========================================================================

  // Old method names for backwards compatibility
  async createSignalLegacy(content, source = 'dashboard', metadata = {}) {
    return this.createSignal(content, source, metadata);
  }
}

export const apiClient = new SAFEApiClient();
export default apiClient;
