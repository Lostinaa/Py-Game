#!/usr/bin/env python3
"""
Test script for the main VBAIgame with automatic menu bypass
"""

import os
import sys
import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math
import numpy as np
from openai import OpenAI
from dotenv import load_dotenv
import time

# Load environment variables
load_dotenv()

# Initialize Pygame
pygame.init()
display = (800, 600)
pygame.display.set_mode(display, DOUBLEBUF|OPENGL)
screen = pygame.display.get_surface()

# Set up OpenGL
glEnable(GL_DEPTH_TEST)
glMatrixMode(GL_PROJECTION)
glLoadIdentity()
gluPerspective(45, (display[0]/display[1]), 0.1, 50.0)
glMatrixMode(GL_MODELVIEW)

# Initialize OpenAI
api_key = os.getenv('OPENAI_API_KEY')
if not api_key:
    print("❌ OPENAI_API_KEY not found in .env file")
    sys.exit(1)
client = OpenAI(api_key=api_key)
print("✅ OpenAI API initialized")

# Set global variables that the DialogueSystem expects
import app
app.WINDOW_WIDTH = 800
app.WINDOW_HEIGHT = 600
app.display_initialized = True

# Import the main game components
from app import DialogueSystem, World, Player, NPC

def main():
    print("🎮 Testing Main VBAIgame Character Interaction")
    print("Controls: WASD to move, Mouse to look, Get close to NPCs to talk")
    print("Press ENTER to send messages, ESC to exit dialogue")
    
    # Initialize game components
    player = Player()
    world = World()
    dialogue = DialogueSystem()
    
    # Create NPCs (same positions as main game)
    hr_npc = NPC(-3.3, 0, -2, "HR")
    ceo_npc = NPC(3.3, 0, 1, "CEO")
    
    interaction_distance = 2.0
    last_interaction_time = 0
    
    running = True
    try:
        pygame.mouse.set_visible(False)
        pygame.event.set_grab(True)
    except pygame.error:
        print("⚠️  Mouse grab not available, continuing anyway...")
    
    print("🎯 Game started! Walk around and approach the NPCs to start conversations.")
    print("   HR (Sarah) is at position (-3.3, 0, -2) - red character")
    print("   CEO (Michael) is at position (3.3, 0, 1) - blue character")
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if dialogue.active:
                        dialogue.active = False
                        print("👋 Conversation ended")
                    else:
                        running = False
                else:
                    dialogue.handle_input(event)
            elif event.type == pygame.MOUSEMOTION:
                x, y = event.rel
                player.update_rotation(x, y)
        
        # Handle movement (only when not in dialogue)
        if not dialogue.active:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_w]: player.move(0, -1)
            if keys[pygame.K_s]: player.move(0, 1)
            if keys[pygame.K_a]: player.move(-1, 0)
            if keys[pygame.K_d]: player.move(1, 0)
        
        # Check NPC interactions
        current_time = time.time()
        if current_time - last_interaction_time > 0.5 and not dialogue.active:
            # Check HR NPC
            dx = player.pos[0] - hr_npc.pos[0]
            dz = player.pos[2] - hr_npc.pos[2]
            hr_distance = math.sqrt(dx*dx + dz*dz)
            
            # Check CEO NPC
            dx = player.pos[0] - ceo_npc.pos[0]
            dz = player.pos[2] - ceo_npc.pos[2]
            ceo_distance = math.sqrt(dx*dx + dz*dz)
            
            if hr_distance < interaction_distance:
                print(f"🎭 Approaching HR (distance: {hr_distance:.2f})")
                dialogue.start_conversation("HR", player.pos)
                last_interaction_time = current_time
            elif ceo_distance < interaction_distance:
                print(f"🎭 Approaching CEO (distance: {ceo_distance:.2f})")
                dialogue.start_conversation("CEO", player.pos)
                last_interaction_time = current_time
        
        # Render
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        
        # Apply player rotation and position
        glRotatef(player.rot[0], 1, 0, 0)
        glRotatef(player.rot[1], 0, 1, 0)
        glTranslatef(-player.pos[0], -player.pos[1], -player.pos[2])
        
        # Draw world and NPCs
        world.draw()
        hr_npc.draw()
        ceo_npc.draw()
        
        # Render dialogue
        dialogue.render()
        
        pygame.display.flip()
        pygame.time.Clock().tick(60)
    
    pygame.quit()
    print("🎮 Game ended")

if __name__ == "__main__":
    main()
