"use client"

import React, { useState, useCallback } from "react"
import { useDropzone } from "react-dropzone"
import { resumeApi } from "@/lib/api"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Progress } from "@/components/ui/progress"
import { Badge } from "@/components/ui/badge"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { 
  Upload, 
  FileText, 
  CheckCircle, 
  AlertCircle, 
  Download,
  Eye,
  Trash2
} from "lucide-react"

interface UploadedFile {
  id: string
  name: string
  size: number
  status: "uploading" | "processing" | "completed" | "error"
  progress: number
  parsedData?: any
  error?: string
}

export default function UploadPage() {
  const [files, setFiles] = useState<UploadedFile[]>([])
  const [isUploading, setIsUploading] = useState(false)

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    setIsUploading(true)
    
    for (const file of acceptedFiles) {
      const fileId = Math.random().toString(36).substr(2, 9)
      const newFile: UploadedFile = {
        id: fileId,
        name: file.name,
        size: file.size,
        status: "uploading",
        progress: 0
      }
      
      setFiles((prev: UploadedFile[]) => [...prev, newFile])
      
      try {
        // Simulate file upload
        await uploadFile(file, fileId)
      } catch (error) {
        setFiles((prev: UploadedFile[]) => prev.map((f: UploadedFile) => 
          f.id === fileId 
            ? { ...f, status: "error", error: "Upload failed" }
            : f
        ))
      }
    }
    
    setIsUploading(false)
  }, [])

  const uploadFile = async (file: File, fileId: string) => {
    const formData = new FormData()
    formData.append('file', file)
    
    // Update progress
    setFiles((prev: UploadedFile[]) => prev.map((f: UploadedFile) => 
      f.id === fileId ? { ...f, status: "processing", progress: 50 } : f
    ))
    
    try {
      const result = await resumeApi.uploadResume(file)
      
      setFiles((prev: UploadedFile[]) => prev.map((f: UploadedFile) => 
        f.id === fileId 
          ? { 
              ...f, 
              status: "completed", 
              progress: 100,
              parsedData: result.parsed_data
            }
          : f
      ))
    } catch (error) {
      setFiles((prev: UploadedFile[]) => prev.map((f: UploadedFile) => 
        f.id === fileId 
          ? { ...f, status: "error", error: "Processing failed" }
          : f
      ))
    }
  }

  const removeFile = (fileId: string) => {
    setFiles((prev: UploadedFile[]) => prev.filter((f: UploadedFile) => f.id !== fileId))
  }

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/msword': ['.doc'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx']
    },
    multiple: true
  })

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "uploading":
      case "processing":
        return <Upload className="h-4 w-4 animate-spin" />
      case "completed":
        return <CheckCircle className="h-4 w-4 text-green-600" />
      case "error":
        return <AlertCircle className="h-4 w-4 text-red-600" />
      default:
        return <FileText className="h-4 w-4" />
    }
  }

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "uploading":
        return <Badge variant="secondary">Uploading</Badge>
      case "processing":
        return <Badge variant="secondary">Processing</Badge>
      case "completed":
        return <Badge>Completed</Badge>
      case "error":
        return <Badge variant="destructive">Error</Badge>
      default:
        return <Badge variant="outline">Pending</Badge>
    }
  }

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Resume Upload</h1>
        <p className="text-muted-foreground">
          Upload candidate resumes for AI-powered parsing and analysis
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Upload Resumes</CardTitle>
        </CardHeader>
        <CardContent>
          <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
              isDragActive 
                ? 'border-primary bg-primary/5' 
                : 'border-muted-foreground/25 hover:border-primary/50'
            }`}
          >
            <input {...getInputProps()} />
            <Upload className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
            {isDragActive ? (
              <p className="text-lg">Drop the files here...</p>
            ) : (
              <div>
                <p className="text-lg mb-2">Drag & drop resumes here, or click to select</p>
                <p className="text-sm text-muted-foreground">
                  Supports PDF, DOC, and DOCX files
                </p>
              </div>
            )}
          </div>
        </CardContent>
      </Card>

      {files.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Upload Progress</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {files.map((file: UploadedFile) => (
                <div key={file.id} className="flex items-center space-x-4 p-4 border rounded-lg">
                  <div className="flex-shrink-0">
                    {getStatusIcon(file.status)}
                  </div>
                  
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between mb-2">
                      <h4 className="font-medium truncate">{file.name}</h4>
                      <div className="flex items-center space-x-2">
                        {getStatusBadge(file.status)}
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => removeFile(file.id)}
                        >
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      </div>
                    </div>
                    
                    <div className="flex items-center justify-between text-sm text-muted-foreground mb-2">
                      <span>{formatFileSize(file.size)}</span>
                      <span>{file.progress}%</span>
                    </div>
                    
                    {(file.status === "uploading" || file.status === "processing") && (
                      <Progress value={file.progress} className="h-2" />
                    )}
                    
                    {file.status === "error" && file.error && (
                      <Alert variant="destructive" className="mt-2">
                        <AlertCircle className="h-4 w-4" />
                        <AlertDescription>{file.error}</AlertDescription>
                      </Alert>
                    )}
                    
                    {file.status === "completed" && file.parsedData && (
                      <div className="mt-2 flex space-x-2">
                        <Button variant="outline" size="sm">
                          <Eye className="h-4 w-4 mr-2" />
                          View Parsed Data
                        </Button>
                        <Button variant="outline" size="sm">
                          <Download className="h-4 w-4 mr-2" />
                          Download
                        </Button>
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {files.length > 0 && files.every(f => f.status === "completed") && (
        <Alert>
          <CheckCircle className="h-4 w-4" />
          <AlertDescription>
            All files have been successfully processed! You can now proceed to score candidates or view the dashboard.
          </AlertDescription>
        </Alert>
      )}
    </div>
  )
}
