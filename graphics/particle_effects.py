#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Particle Effects - Animated particle background for ZauberPoets Launcher
"""

from PyQt6.QtWidgets import QGraphicsView, QGraphicsScene
from PyQt6.QtCore import QTimer, QPointF, Qt
from PyQt6.QtGui import QPen, QColor
import random


class Particle:
    def __init__(self, x, y, vx, vy, color, size):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.life = 255
        self.max_life = 255
        
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 2
        return self.y > 500


class ParticleBackground(QGraphicsView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(800, 600)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setFrameStyle(0)
        
        self.scene = QGraphicsScene()
        self.setScene(self.scene)
        
        self.particles = []
        self.spawn_timer = QTimer()
        self.spawn_timer.timeout.connect(self.spawn_particle)
        self.spawn_timer.start(50)
        
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_particles)
        self.update_timer.start(30)
        
        self.colors = [
            QColor(255, 79, 0, 100),   # Orange (accent color)
            QColor(255, 255, 255, 80), # White
            QColor(255, 107, 53, 80),  # Lighter orange
            QColor(255, 165, 0, 60),   # Amber
            QColor(255, 200, 100, 50), # Light orange
        ]
        
        self.init_particles()
    
    def init_particles(self):
        """Initialize initial particles"""
        for _ in range(50):
            self.spawn_particle()
    
    def spawn_particle(self):
        """Spawn a new particle at top of screen"""
        x = random.uniform(0, 800)
        y = -10
        vx = random.uniform(-0.5, 0.5)
        vy = random.uniform(1, 3)
        color = random.choice(self.colors)
        size = random.uniform(1, 4)
        
        particle = Particle(x, y, vx, vy, color, size)
        self.scene.addEllipse(
            x, y, size, size,
            pen=QPen(color),
            brush=color
        )
        self.particles.append(particle)
    
    def update_particles(self):
        """Update all particles"""
        to_remove = []
        
        for i, particle in enumerate(self.particles):
            particle.update()
            
            # Update scene item
            item = self.scene.items()[i]
            item.setRect(particle.x, particle.y, particle.size, particle.size)
            
            if particle.life <= 0 or particle.y > 600:
                to_remove.append(i)
        
        # Remove particles that are out of bounds or dead
        for i in sorted(to_remove, reverse=True):
            self.scene.removeItem(self.scene.items()[i])
            del self.particles[i]
        
        # Maintain a fixed number of particles
        while len(self.particles) < 30:
            self.spawn_particle()