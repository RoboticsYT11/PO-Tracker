import React, { useState } from 'react'
import { useForm } from 'react-hook-form'
import api from '../services/api'
import toast from 'react-hot-toast'
import { SearchIcon, PackageIcon } from 'lucide-react'

const FactoryEntry = () => {
  const [poNumber, setPONumber] = useState('')
  const [poData, setPOData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [submitting, setSubmitting] = useState(false)

  const { register, handleSubmit, reset, formState: { errors } } = useForm()

  const searchPO = async () => {
    if (!poNumber.trim()) {
      toast.error('Please enter a PO number')
      return
    }

    setLoading(true)
    try {
      const response = await api.get(`/pos?po_number=${poNumber}&limit=1`)
      const pos = response.data.items
      
      if (pos.length === 0) {
        toast.error('PO not found')
        setPOData(null)
        return
      }

      const po = pos[0]
      const detailResponse = await api.get(`/pos/${po.id}`)
      setPOData(detailResponse.data)
      toast.success('PO found!')
    } catch (error) {
      toast.error('Failed to fetch PO')
      setPOData(null)
    } finally {
      setLoading(false)
    }
  }

  const onSubmit = async (data) => {
    if (!poData) return

    setSubmitting(true)
    try {
      const items = []
      
      // Collect items with received quantities
      poData.items.forEach((item, index) => {
        const receivedQty = parseFloat(data[`item_${item.id}`] || 0)
        if (receivedQty > 0) {
          items.push({
            item_id: item.id,
            quantity_received: receivedQty
          })
        }
      })

      if (items.length === 0) {
        toast.error('Please enter at least one received quantity')
        return
      }

      await api.post(`/pos/${poData.id}/receive`, {
        items,
        notes: data.notes || ''
      })

      toast.success('Items received successfully!')
      reset()
      // Refresh PO data
      const detailResponse = await api.get(`/pos/${poData.id}`)
      setPOData(detailResponse.data)
    } catch (error) {
      toast.error('Failed to record receipt')
    } finally {
      setSubmitting(false)
    }
  }

  const getStatusColor = (status) => {
    switch (status) {
      case 'Pending':
        return 'bg-yellow-100 text-yellow-800'
      case 'Remaining':
        return 'bg-blue-100 text-blue-800'
      case 'Completed':
        return 'bg-green-100 text-green-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Factory Entry</h1>
        <p className="text-gray-600">Record material receipts</p>
      </div>

      {/* PO Search */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Search Purchase Order</h2>
        <div className="flex gap-4">
          <div className="flex-1">
            <input
              type="text"
              value={poNumber}
              onChange={(e) => setPONumber(e.target.value)}
              className="input-field"
              placeholder="Enter PO Number"
              onKeyPress={(e) => e.key === 'Enter' && searchPO()}
            />
          </div>
          <button
            onClick={searchPO}
            disabled={loading}
            className="btn-primary flex items-center"
          >
            <SearchIcon className="w-4 h-4 mr-2" />
            {loading ? 'Searching...' : 'Search'}
          </button>
        </div>
      </div>

      {/* PO Details and Receiving Form */}
      {poData && (
        <div className="space-y-6">
          {/* PO Info */}
          <div className="card">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-gray-900">PO Details</h2>
              <span className={`inline-flex px-3 py-1 text-sm font-semibold rounded-full ${getStatusColor(poData.status)}`}>
                {poData.status}
              </span>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <p className="text-sm font-medium text-gray-500">PO Number</p>
                <p className="text-lg font-semibold text-gray-900">{poData.po_number}</p>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-500">Vendor</p>
                <p className="text-lg font-semibold text-gray-900">{poData.vendor_name}</p>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-500">PO Date</p>
                <p className="text-lg font-semibold text-gray-900">
                  {new Date(poData.po_date).toLocaleDateString()}
                </p>
              </div>
            </div>
          </div>

          {/* Receiving Form */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Record Receipt</h2>
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Item Name
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Item Code
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Ordered Qty
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Already Received
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Remaining
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Receive Now
                      </th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {poData.items.map((item) => (
                      <tr key={item.id}>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="flex items-center">
                            <PackageIcon className="w-5 h-5 text-gray-400 mr-2" />
                            <div>
                              <div className="text-sm font-medium text-gray-900">
                                {item.item_name}
                              </div>
                            </div>
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                          {item.item_code || '-'}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          {item.quantity_ordered} {item.unit}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          {item.quantity_received} {item.unit}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          {item.quantity_remaining} {item.unit}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <input
                            type="number"
                            step="0.01"
                            min="0"
                            max={item.quantity_remaining}
                            {...register(`item_${item.id}`, {
                              min: 0,
                              max: item.quantity_remaining
                            })}
                            className="w-24 px-2 py-1 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-primary-500"
                            placeholder="0"
                            disabled={item.quantity_remaining <= 0}
                          />
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Notes (Optional)
                </label>
                <textarea
                  {...register('notes')}
                  rows={3}
                  className="input-field"
                  placeholder="Add any notes about the receipt..."
                />
              </div>

              <div className="flex justify-end">
                <button
                  type="submit"
                  disabled={submitting}
                  className="btn-primary"
                >
                  {submitting ? 'Recording...' : 'Record Receipt'}
                </button>
              </div>
            </form>
          </div>

          {/* Receipt History */}
          {poData.receipts_history && poData.receipts_history.length > 0 && (
            <div className="card">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Receipt History</h2>
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Date
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Quantity Received
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Notes
                      </th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {poData.receipts_history.map((receipt) => (
                      <tr key={receipt.id}>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          {new Date(receipt.received_at).toLocaleString()}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          {receipt.quantity_received}
                        </td>
                        <td className="px-6 py-4 text-sm text-gray-500">
                          {receipt.notes || '-'}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default FactoryEntry