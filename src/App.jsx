import { useState, useRef } from 'react'
import { Button } from '@/components/ui/button.jsx'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Input } from '@/components/ui/input.jsx'
import { Label } from '@/components/ui/label.jsx'
import { Upload, Palette, Download, Loader2 } from 'lucide-react'
import './App.css'

function App() {
  const [selectedImage, setSelectedImage] = useState(null)
  const [processedImage, setProcessedImage] = useState(null)
  const [selectedColor, setSelectedColor] = useState('#ffff00')
  const [isProcessing, setIsProcessing] = useState(false)
  const [dominantColor, setDominantColor] = useState(null)
  const [error, setError] = useState(null)
  const fileInputRef = useRef(null)

  const handleImageUpload = (event) => {
    const file = event.target.files[0]
    if (file) {
      const reader = new FileReader()
      reader.onload = (e) => {
        setSelectedImage(e.target.result)
        setProcessedImage(null)
        setDominantColor(null)
        setError(null)
      }
      reader.readAsDataURL(file)
    }
  }

  const processImage = async () => {
    if (!selectedImage) return

    setIsProcessing(true)
    setError(null)
    
    try {
      const response = await fetch('http://localhost:5000/process-image', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          image: selectedImage,
          color: selectedColor
        })
      })

      const result = await response.json()

      if (result.success) {
        setProcessedImage(result.processed_image)
        setDominantColor(result.dominant_color)
      } else {
        setError(result.error || 'Erro ao processar a imagem')
      }
    } catch (err) {
      setError('Erro de conexão com o servidor: ' + err.message)
    } finally {
      setIsProcessing(false)
    }
  }

  const downloadImage = () => {
    if (processedImage) {
      const link = document.createElement('a')
      link.href = processedImage
      link.download = 'blusa_recolorida.png'
      link.click()
    }
  }

  const colorPresets = [
    { name: 'Vermelho', value: '#ff0000' },
    { name: 'Azul', value: '#0000ff' },
    { name: 'Verde', value: '#00ff00' },
    { name: 'Amarelo', value: '#ffff00' },
    { name: 'Rosa', value: '#ff69b4' },
    { name: 'Roxo', value: '#800080' },
    { name: 'Laranja', value: '#ffa500' },
    { name: 'Ciano', value: '#00ffff' }
  ]

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-4">
      <div className="max-w-6xl mx-auto">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">
            Alterador de Cor de Blusa com IA
          </h1>
          <p className="text-lg text-gray-600">
            Identifique e altere a cor da blusa automaticamente usando inteligência artificial
          </p>
        </div>

        {error && (
          <div className="mb-4 p-4 bg-red-100 border border-red-400 text-red-700 rounded">
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Upload e Controles */}
          <Card className="h-fit">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Upload className="w-5 h-5" />
                Upload da Imagem
              </CardTitle>
              <CardDescription>
                Faça upload de uma foto com uma modelo vestindo uma blusa
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label htmlFor="image-upload">Selecionar Imagem</Label>
                <Input
                  id="image-upload"
                  type="file"
                  accept="image/*"
                  onChange={handleImageUpload}
                  ref={fileInputRef}
                  className="mt-1"
                />
              </div>

              {selectedImage && (
                <div className="space-y-4">
                  <div>
                    <Label htmlFor="color-picker">Cor Desejada</Label>
                    <div className="flex items-center gap-2 mt-1">
                      <Input
                        id="color-picker"
                        type="color"
                        value={selectedColor}
                        onChange={(e) => setSelectedColor(e.target.value)}
                        className="w-16 h-10 p-1 border rounded"
                      />
                      <span className="text-sm text-gray-600">{selectedColor}</span>
                    </div>
                  </div>

                  <div>
                    <Label>Cores Pré-definidas</Label>
                    <div className="grid grid-cols-4 gap-2 mt-2">
                      {colorPresets.map((color) => (
                        <Button
                          key={color.value}
                          variant="outline"
                          size="sm"
                          onClick={() => setSelectedColor(color.value)}
                          className="h-10 p-1"
                          style={{ backgroundColor: color.value }}
                          title={color.name}
                        >
                          <span className="sr-only">{color.name}</span>
                        </Button>
                      ))}
                    </div>
                  </div>

                  {dominantColor && (
                    <div className="p-3 bg-gray-50 rounded-lg">
                      <Label>Cor Detectada na Blusa</Label>
                      <div className="flex items-center gap-2 mt-1">
                        <div
                          className="w-6 h-6 rounded border"
                          style={{ backgroundColor: dominantColor }}
                        ></div>
                        <span className="text-sm text-gray-600">{dominantColor}</span>
                      </div>
                    </div>
                  )}

                  <Button
                    onClick={processImage}
                    disabled={isProcessing}
                    className="w-full"
                  >
                    {isProcessing ? (
                      <>
                        <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                        Processando...
                      </>
                    ) : (
                      <>
                        <Palette className="w-4 h-4 mr-2" />
                        Alterar Cor da Blusa
                      </>
                    )}
                  </Button>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Visualização das Imagens */}
          <Card>
            <CardHeader>
              <CardTitle>Resultado</CardTitle>
              <CardDescription>
                Visualize a imagem original e o resultado processado
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {selectedImage && (
                  <div>
                    <Label>Imagem Original</Label>
                    <div className="mt-2 border rounded-lg overflow-hidden">
                      <img
                        src={selectedImage}
                        alt="Imagem original"
                        className="w-full h-auto max-h-64 object-contain"
                      />
                    </div>
                  </div>
                )}

                {processedImage && (
                  <div>
                    <Label>Imagem Processada</Label>
                    <div className="mt-2 border rounded-lg overflow-hidden">
                      <img
                        src={processedImage}
                        alt="Imagem processada"
                        className="w-full h-auto max-h-64 object-contain"
                      />
                    </div>
                    <Button
                      onClick={downloadImage}
                      variant="outline"
                      className="w-full mt-2"
                    >
                      <Download className="w-4 h-4 mr-2" />
                      Baixar Imagem Processada
                    </Button>
                  </div>
                )}

                {!selectedImage && (
                  <div className="text-center py-12 text-gray-500">
                    <Upload className="w-12 h-12 mx-auto mb-4 opacity-50" />
                    <p>Faça upload de uma imagem para começar</p>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Informações sobre o Algoritmo */}
        <Card className="mt-6">
          <CardHeader>
            <CardTitle>Como Funciona</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
              <div className="text-center">
                <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-2">
                  <span className="text-blue-600 font-bold">1</span>
                </div>
                <h3 className="font-semibold mb-1">Segmentação</h3>
                <p className="text-gray-600">
                  O algoritmo identifica e segmenta a blusa na imagem usando técnicas de visão computacional
                </p>
              </div>
              <div className="text-center">
                <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-2">
                  <span className="text-green-600 font-bold">2</span>
                </div>
                <h3 className="font-semibold mb-1">Detecção de Cor</h3>
                <p className="text-gray-600">
                  Analisa a cor dominante da blusa segmentada no espaço de cores HSV
                </p>
              </div>
              <div className="text-center">
                <div className="w-12 h-12 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-2">
                  <span className="text-purple-600 font-bold">3</span>
                </div>
                <h3 className="font-semibold mb-1">Re-colorização</h3>
                <p className="text-gray-600">
                  Altera a matiz da blusa preservando texturas e sombras originais
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

export default App

