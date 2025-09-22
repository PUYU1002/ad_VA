import { ref } from 'vue'
import { defineStore } from 'pinia'

export const useCaseStore = defineStore('case', () => {
  const currentCase = ref(null)
  const selectedCases = ref([])
  const isLoading = ref(false)
  const filters = ref({
    platform: '',
    violation_type: '',
    product_category: '',
    min_amount: null,
    max_amount: null,
    search_query: ''
  })

  const setCurrentCase = (caseData) => {
    currentCase.value = caseData
  }

  const setSelectedCases = (cases) => {
    selectedCases.value = cases
  }

  const setLoading = (status) => {
    isLoading.value = status
  }

  const updateFilters = (newFilters) => {
    filters.value = { ...filters.value, ...newFilters }
  }

  const clearFilters = () => {
    filters.value = {
      platform: '',
      violation_type: '',
      product_category: '',
      min_amount: null,
      max_amount: null,
      search_query: ''
    }
  }

  return {
    currentCase,
    selectedCases,
    isLoading,
    filters,
    setCurrentCase,
    setSelectedCases,
    setLoading,
    updateFilters,
    clearFilters
  }
})
