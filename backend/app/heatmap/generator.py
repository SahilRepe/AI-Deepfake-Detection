"""
Grad-CAM Heatmap Generator for Explainable AI
"""

import torch
import cv2
import numpy as np
import os
from datetime import datetime

class GradCAM:
    def __init__(self, model):
        self.model = model
        self.gradients = None
        self.activations = None
        
        # Register hooks
        def forward_hook(module, input, output):
            self.activations = output.detach()
        
        def backward_hook(module, grad_input, grad_output):
            self.gradients = grad_output[0].detach()
        
        # Find the last convolutional layer
        target_layer = self._find_last_conv_layer(model)
        
        if target_layer is None:
            print("⚠️ No conv layer found, using fallback")
            # Fallback: use any module
            for name, module in model.named_modules():
                if isinstance(module, (torch.nn.Conv2d, torch.nn.ConvTranspose2d)):
                    target_layer = module
                    break
        
        if target_layer:
            target_layer.register_forward_hook(forward_hook)
            target_layer.register_full_backward_hook(backward_hook)
            print(f"✅ Grad-CAM hooked to: {target_layer.__class__.__name__}")
        else:
            print("❌ Could not find suitable layer for Grad-CAM")
    
    def _find_last_conv_layer(self, model):
        """Find the last convolutional layer in the model"""
        last_conv = None
        for name, module in model.named_modules():
            if isinstance(module, (torch.nn.Conv2d, torch.nn.ConvTranspose2d)):
                last_conv = module
        return last_conv
    
    def generate(self, input_tensor, target_class=None):
        """
        Generate Grad-CAM heatmap for input
        
        Args:
            input_tensor: Input image tensor [batch, channels, height, width]
            target_class: Target class (None = uses model's prediction)
        
        Returns:
            heatmap: Numpy array of heatmap
        """
        self.model.zero_grad()
        
        # Forward pass
        output = self.model(input_tensor)
        
        # Handle different output types
        if isinstance(output, tuple):
            output = output[0]
        
        if target_class is None:
            # Get predicted class
            if output.dim() > 1:
                target_class = output.argmax(dim=1).item()
            else:
                target_class = 0
        
        # Create one-hot vector for target class
        if output.dim() > 1:
            one_hot = torch.zeros_like(output)
            one_hot[0][target_class] = 1
        else:
            one_hot = torch.zeros(1, 1)
            one_hot[0][0] = 1
        
        # Backward pass
        self.model.zero_grad()
        output.backward(gradient=one_hot, retain_graph=True)
        
        # Check if gradients and activations exist
        if self.gradients is None or self.activations is None:
            print("⚠️ Gradients or activations not captured")
            # Return blank heatmap
            return np.zeros((input_tensor.shape[2], input_tensor.shape[3]))
        
        # Generate heatmap
        weights = self.gradients.mean(dim=[2, 3], keepdim=True)
        heatmap = (weights * self.activations).sum(dim=1, keepdim=True)
        heatmap = torch.relu(heatmap)
        
        # Normalize
        heatmap = heatmap.squeeze().cpu().numpy()
        
        # Handle different dimensions
        if heatmap.ndim == 2:
            pass
        elif heatmap.ndim == 3:
            heatmap = heatmap[0]
        else:
            heatmap = heatmap.reshape(heatmap.shape[-2], heatmap.shape[-1])
        
        # Normalize to 0-1
        heatmap_min = heatmap.min()
        heatmap_max = heatmap.max()
        if heatmap_max - heatmap_min > 1e-8:
            heatmap = (heatmap - heatmap_min) / (heatmap_max - heatmap_min)
        else:
            heatmap = np.zeros_like(heatmap)
        
        return heatmap
    
    def overlay_heatmap(self, heatmap, frame, alpha=0.5):
        """
        Overlay heatmap on original frame
        
        Args:
            heatmap: Numpy array of heatmap
            frame: Original image frame (BGR or RGB)
            alpha: Transparency factor
        
        Returns:
            overlayed: Image with heatmap overlay
        """
        # Resize heatmap to match frame size
        heatmap = cv2.resize(heatmap, (frame.shape[1], frame.shape[0]))
        heatmap = np.uint8(255 * heatmap)
        heatmap = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)
        
        # Convert frame to RGB if needed
        if len(frame.shape) == 2:
            frame = cv2.cvtColor(frame, cv2.COLOR_GRAY2RGB)
        elif frame.shape[2] == 4:
            frame = cv2.cvtColor(frame, cv2.COLOR_RGBA2RGB)
        elif frame.shape[2] == 3 and not isinstance(frame[0,0,0], np.uint8):
            frame = (frame * 255).astype(np.uint8)
        
        # Overlay
        overlayed = cv2.addWeighted(frame, 1-alpha, heatmap, alpha, 0)
        return overlayed
    
    def save_heatmap(self, heatmap, frame, save_path):
        """Save heatmap overlay to file"""
        # Create directory if not exists
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        
        overlayed = self.overlay_heatmap(heatmap, frame)
        cv2.imwrite(save_path, cv2.cvtColor(overlayed, cv2.COLOR_RGB2BGR))
        return save_path


def create_gradcam(model):
    """Factory function to create GradCAM instance"""
    return GradCAM(model)


# Test function
def test_gradcam():
    """Simple test for GradCAM"""
    print("Testing GradCAM...")
    
    # Create dummy model
    class DummyModel(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.conv1 = torch.nn.Conv2d(3, 64, 3, padding=1)
            self.relu = torch.nn.ReLU()
            self.conv2 = torch.nn.Conv2d(64, 128, 3, padding=1)
            self.pool = torch.nn.AdaptiveAvgPool2d(1)
            self.fc = torch.nn.Linear(128, 2)
        
        def forward(self, x):
            x = self.relu(self.conv1(x))
            x = self.relu(self.conv2(x))
            x = self.pool(x).view(x.size(0), -1)
            x = self.fc(x)
            return x
    
    model = DummyModel()
    gradcam = GradCAM(model)
    
    # Test with random input
    test_input = torch.randn(1, 3, 224, 224)
    heatmap = gradcam.generate(test_input)
    
    print(f"✅ Heatmap shape: {heatmap.shape}")
    print(f"✅ Heatmap range: [{heatmap.min():.3f}, {heatmap.max():.3f}]")
    
    return gradcam


if __name__ == "__main__":
    test_gradcam()