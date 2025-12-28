import React, { useState } from 'react'
import { useForm, useFieldArray } from 'react-hook-form'
import api from '../services/api'
import toast from 'react-hot-toast'
import { PlusIcon, TrashIcon, UploadIcon } from 'lucide-react'

const POGenerator = () => {
  const [uploading, setUploading] = useState(false)
  const [extractedData, setExtractedData] = useState(null)
  const [creating, setCreating] = useState(false)

  const { register, control, handleSubmit, setValue, watch, reset, formState: { errors } } = useForm({
    defaultValues: {
      po_number: '',
      vendor_name: '',
      po_date: '',
      total_amount: 0,
      items: [{ item_name: '', item_code: '', quantity_ordered: 1, unit: 'PCS', unit_price: 0 }]
    }
  })

  const { fields, append, remove } = useFieldArray({
    control,
    name: 'items'
  })

  const handleFileUpload = async (event) => {
    const file = event.target.files[0]
    if (!file) return

    setUploading(true)
    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await api.post('/pos/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })

      const { extracted_data } = response.data
      setExtractedData(extracted_data)

      // Populate form with extracted data
      if (extracted_data.po_number) {
        setValue('po_number', extracted_data.po_number)
      }
      if (extracted_data.vendor_name) {
        setValue('vendor_name', extracted_data.vendor_name)
      }
      if (extracted_data.po_date) {
        setValue('po_date', new Date(extracted_data.po_date).toISOString().split('T')[0])
      }
      if (extracted_data.items && extracted_data.items.length > 0) {
        // Clear existing items and add extracted ones
        remove()
        extracted_data.items.forEach(item => {
          append({
            item_name: item.item_name || '',
            item_code: item.item_code || '',
            quantity_ordered: item.quantity_ordered || 1,
            unit: item.unit || 'PCS',
            unit_price: item.unit_price || 0
          })
        })
      }

      toast.success('File uploaded and data extracted successfully!')
    } catch (error) {
      toast.error('Failed to upload file or extract data')
    } finally {
      setUploading(false)
    }
  }

  const onSubmit = async (data) => {
    setCreating(true)
    try {
      // Convert date string to ISO format
      const poData = {
        ...data,
        po_date: new Date(data.po_date).toISOString(),
        total_amount: parseFloat(data.total_amount) || 0
      }

      await api.post('/pos', poData)
      toast.success('Purchase Order created successfully!')
      reset()
      setExtractedData(null)
    } catch (error) {
      toast.error('Failed to create Purchase Order')
    } finally {
      setCreating(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">PO Generator</h1>
        <p className="text-gray-600">Upload and create purchase orders</p>
      </div>

      {/* File Upload Section */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Upload PO Document</h2>
        <div className="border-2 border-dashed border-gray-300 rounded-lg p-6">
          <div className="text-center">
            <UploadIcon className="mx-auto h-12 w-12 text-gray-400" />
            <div className="mt-4">
              <label htmlFor="file-upload" className="cursor-pointer">
                <span className="mt-2 block text-sm font-medium text-gray-900">
                  Upload PDF, DOC, or Image file
                </span>
                <input
                  id="file-upload"
                  name="file-upload"
                  type="file"
                  className="sr-only"
                  accept=".pdf,.doc,.docx,.jpg,.jpeg,.png,.tiff"
                  onChange={handleFileUpload}
                  disabled={uploading}
                />
                <span className="btn-primary mt-2 inline-block">
                  {uploading ? 'Uploading...' : 'Choose file'}
                </span>
              </label>
            </div>
            <p className="mt-2 text-xs text-gray-500">
              PDF, DOC, DOCX, JPG, PNG, TIFF up to 10MB
            </p>
          </div>
        </div>
      </div>

      {/* PO Form */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Purchase Order Details</h2>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
          {/* Basic PO Info */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                PO Number *
              </label>
              <input
                type="text"
                {...register('po_number', { required: 'PO Number is required' })}
                className="input-field"
                placeholder="Enter PO number"
              />
              {errors.po_number && (
                <p className="mt-1 text-sm text-red-600">{errors.po_number.message}</p>
              )}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Vendor Name *
              </label>
              <input
                type="text"
                {...register('vendor_name', { required: 'Vendor name is required' })}
                className="input-field"
                placeholder="Enter vendor name"
              />
              {errors.vendor_name && (
                <p className="mt-1 text-sm text-red-600">{errors.vendor_name.message}</p>
              )}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                PO Date *
              </label>
              <input
                type="date"
                {...register('po_date', { required: 'PO date is required' })}
                className="input-field"
              />
              {errors.po_date && (
                <p className="mt-1 text-sm text-red-600">{errors.po_date.message}</p>
              )}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Total Amount
              </label>
              <input
                type="number"
                step="0.01"
                {...register('total_amount')}
                className="input-field"
                placeholder="0.00"
              />
            </div>
          </div>

          {/* Items Section */}
          <div>
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-medium text-gray-900">Items</h3>
              <button
                type="button"
                onClick={() => append({ item_name: '', item_code: '', quantity_ordered: 1, unit: 'PCS', unit_price: 0 })}
                className="btn-primary flex items-center"
              >
                <PlusIcon className="w-4 h-4 mr-2" />
                Add Item
              </button>
            </div>

            <div className="space-y-4">
              {fields.map((field, index) => (
                <div key={field.id} className="border border-gray-200 rounded-lg p-4">
                  <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Item Name *
                      </label>
                      <input
                        type="text"
                        {...register(`items.${index}.item_name`, { required: 'Item name is required' })}
                        className="input-field"
                        placeholder="Enter item name"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Item Code
                      </label>
                      <input
                        type="text"
                        {...register(`items.${index}.item_code`)}
                        className="input-field"
                        placeholder="Enter item code"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Quantity *
                      </label>
                      <input
                        type="number"
                        step="0.01"
                        {...register(`items.${index}.quantity_ordered`, { required: 'Quantity is required', min: 0.01 })}
                        className="input-field"
                        placeholder="1"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Unit *
                      </label>
                      <input
                        type="text"
                        {...register(`items.${index}.unit`, { required: 'Unit is required' })}
                        className="input-field"
                        placeholder="PCS"
                      />
                    </div>

                    <div className="flex items-end">
                      <div className="flex-1">
                        <label className="block text-sm font-medium text-gray-700 mb-1">
                          Unit Price
                        </label>
                        <input
                          type="number"
                          step="0.01"
                          {...register(`items.${index}.unit_price`)}
                          className="input-field"
                          placeholder="0.00"
                        />
                      </div>
                      {fields.length > 1 && (
                        <button
                          type="button"
                          onClick={() => remove(index)}
                          className="ml-2 p-2 text-red-600 hover:text-red-800"
                        >
                          <TrashIcon className="w-5 h-5" />
                        </button>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Submit Button */}
          <div className="flex justify-end">
            <button
              type="submit"
              disabled={creating}
              className="btn-primary"
            >
              {creating ? 'Creating...' : 'Create Purchase Order'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default POGenerator