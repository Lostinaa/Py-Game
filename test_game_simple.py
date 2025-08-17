#!/usr/bin/env python3
"""
Simplified test version of VBAIgame focusing on character interaction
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

class SimpleDialogueSystem:
    def __init__(self):
        self.active = False
        self.user_input = ""
        self.npc_message = ""
        self.current_npc = None
        self.conversation_history = []
        
        # Initialize font
        pygame.font.init()
        self.font = pygame.font.Font(None, 24)
        
    def start_conversation(self, npc_role):
        self.active = True
        self.current_npc = npc_role
        print(f"🎭 Starting conversation with {npc_role}")
        
        # Set up NPC personality
        if npc_role == "HR":
            system_prompt = """You are Sarah Chen, HR Director at Venture Builder AI. 
            Be warm, professional, and helpful. Keep responses concise (2-3 sentences)."""
            greeting = "Hello! I'm Sarah, the HR Director. How can I assist you today?"
        else:  # CEO
            system_prompt = """You are Michael Chen, CEO of Venture Builder AI. 
            Be visionary, approachable, and strategic. Keep responses concise (2-3 sentences)."""
            greeting = "Hello! I'm Michael, the CEO. What can I do for you today?"
        
        self.npc_message = greeting
        self.conversation_history = [
            {"role": "system", "content": system_prompt},
            {"role": "assistant", "content": greeting}
        ]
        
    def send_message(self):
        if not self.user_input.strip():
            return
            
        # Add user message to history
        self.conversation_history.append({"role": "user", "content": self.user_input.strip()})
        
        try:
            # Get AI response
            response = client.chat.completions.create(
                model="gpt-4-0125-preview",
                messages=self.conversation_history,
                temperature=0.85,
                max_tokens=100
            )
            
            ai_message = response.choices[0].message.content
            self.npc_message = ai_message
            self.conversation_history.append({"role": "assistant", "content": ai_message})
            
            print(f"🤖 {self.current_npc}: {ai_message}")
            
        except Exception as e:
            self.npc_message = "I apologize, but I'm having trouble connecting right now."
            print(f"❌ Error: {e}")
        
        self.user_input = ""
        
    def handle_input(self, event):
        if not self.active:
            return
            
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.active = False
                print("👋 Conversation ended")
            elif event.key == pygame.K_RETURN and self.user_input.strip():
                print(f"👤 You: {self.user_input}")
                self.send_message()
            elif event.key == pygame.K_BACKSPACE:
                self.user_input = self.user_input[:-1]
            elif event.unicode.isprintable():
                self.user_input += event.unicode
                
    def render(self):
        if not self.active:
            return
            
        # Create a simple dialogue box
        surface = pygame.Surface((800, 600), pygame.SRCALPHA)
        
        # Dark background
        pygame.draw.rect(surface, (0, 0, 0, 200), (50, 400, 700, 150))
        pygame.draw.rect(surface, (255, 255, 255), (50, 400, 700, 150), 2)
        
        # NPC message
        if self.npc_message:
            text_surface = self.font.render(self.npc_message, True, (255, 255, 255))
            surface.blit(text_surface, (70, 420))
        
        # User input
        input_text = "> " + self.user_input + "_"
        input_surface = self.font.render(input_text, True, (255, 255, 255))
        surface.blit(input_surface, (70, 480))
        
        # Instructions
        instructions = "Press Enter to send, Escape to exit"
        inst_surface = self.font.render(instructions, True, (200, 200, 200))
        surface.blit(inst_surface, (70, 520))
        
        # Convert to OpenGL texture and render
        texture_data = pygame.image.tostring(surface, "RGBA", True)
        
        glPushAttrib(GL_ALL_ATTRIB_BITS)
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, 800, 600, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        glDisable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glEnable(GL_TEXTURE_2D)
        
        texture = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, 800, 600, 0, GL_RGBA, GL_UNSIGNED_BYTE, texture_data)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        
        glBegin(GL_QUADS)
        glTexCoord2f(0, 0); glVertex2f(0, 0)
        glTexCoord2f(1, 0); glVertex2f(800, 0)
        glTexCoord2f(1, 1); glVertex2f(800, 600)
        glTexCoord2f(0, 1); glVertex2f(0, 600)
        glEnd()
        
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        glPopMatrix()
        glPopAttrib()

class SimpleWorld:
    def __init__(self):
        self.size = 5
        
    def draw(self):
        # Draw floor
        glBegin(GL_QUADS)
        glColor3f(0.76, 0.6, 0.42)  # Light wood
        glVertex3f(-self.size, 0, -self.size)
        glVertex3f(-self.size, 0, self.size)
        glVertex3f(self.size, 0, self.size)
        glVertex3f(self.size, 0, -self.size)
        glEnd()
        
        # Draw walls
        glBegin(GL_QUADS)
        glColor3f(0.85, 0.85, 0.85)  # Light gray
        
        # Front wall
        glVertex3f(-self.size, 0, -self.size)
        glVertex3f(self.size, 0, -self.size)
        glVertex3f(self.size, 2, -self.size)
        glVertex3f(-self.size, 2, -self.size)
        
        # Back wall
        glVertex3f(-self.size, 0, self.size)
        glVertex3f(self.size, 0, self.size)
        glVertex3f(self.size, 2, self.size)
        glVertex3f(-self.size, 2, self.size)
        
        # Left wall
        glVertex3f(-self.size, 0, -self.size)
        glVertex3f(-self.size, 0, self.size)
        glVertex3f(-self.size, 2, self.size)
        glVertex3f(-self.size, 2, -self.size)
        
        # Right wall
        glVertex3f(self.size, 0, -self.size)
        glVertex3f(self.size, 0, self.size)
        glVertex3f(self.size, 2, self.size)
        glVertex3f(self.size, 2, -self.size)
        glEnd()

class SimplePlayer:
    def __init__(self):
        self.pos = [0, 0.5, 0]
        self.rot = [0, 0, 0]
        self.speed = 0.3
        
    def move(self, dx, dz):
        angle = math.radians(-self.rot[1])
        move_x = (dx * math.cos(angle) + dz * math.sin(angle)) * self.speed
        move_z = (-dx * math.sin(angle) + dz * math.cos(angle)) * self.speed
        
        new_x = self.pos[0] + move_x
        new_z = self.pos[2] + move_z
        
        room_limit = 4.5
        if abs(new_x) < room_limit:
            self.pos[0] = new_x
        if abs(new_z) < room_limit:
            self.pos[2] = new_z

    def update_rotation(self, dx, dy):
        self.rot[1] += dx * 0.5

class SimpleNPC:
    def __init__(self, x, y, z, role):
        self.pos = [x, y, z]
        self.role = role
        self.color = (0.8, 0.2, 0.2) if role == "HR" else (0.2, 0.3, 0.8)
        
    def draw(self):
        glPushMatrix()
        glTranslatef(self.pos[0], self.pos[1], self.pos[2])
        
        # Draw simple cube for NPC
        glColor3f(*self.color)
        glBegin(GL_QUADS)
        # Front face
        glVertex3f(-0.2, -0.5, 0.2)
        glVertex3f(0.2, -0.5, 0.2)
        glVertex3f(0.2, 0.5, 0.2)
        glVertex3f(-0.2, 0.5, 0.2)
        # Back face
        glVertex3f(-0.2, -0.5, -0.2)
        glVertex3f(0.2, -0.5, -0.2)
        glVertex3f(0.2, 0.5, -0.2)
        glVertex3f(-0.2, 0.5, -0.2)
        # Left face
        glVertex3f(-0.2, -0.5, -0.2)
        glVertex3f(-0.2, -0.5, 0.2)
        glVertex3f(-0.2, 0.5, 0.2)
        glVertex3f(-0.2, 0.5, -0.2)
        # Right face
        glVertex3f(0.2, -0.5, -0.2)
        glVertex3f(0.2, -0.5, 0.2)
        glVertex3f(0.2, 0.5, 0.2)
        glVertex3f(0.2, 0.5, -0.2)
        # Top face
        glVertex3f(-0.2, 0.5, -0.2)
        glVertex3f(0.2, 0.5, -0.2)
        glVertex3f(0.2, 0.5, 0.2)
        glVertex3f(-0.2, 0.5, 0.2)
        glEnd()
        
        glPopMatrix()

def main():
    print("🎮 Starting Simplified VBAIgame Test")
    print("Controls: WASD to move, Mouse to look, Get close to NPCs to talk")
    
    player = SimplePlayer()
    world = SimpleWorld()
    dialogue = SimpleDialogueSystem()
    
    # Create NPCs
    hr_npc = SimpleNPC(-3, 0.5, -2, "HR")
    ceo_npc = SimpleNPC(3, 0.5, 2, "CEO")
    
    interaction_distance = 2.0
    last_interaction_time = 0
    
    running = True
    pygame.mouse.set_visible(False)
    pygame.event.set_grab(True)
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if dialogue.active:
                        dialogue.active = False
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
                dialogue.start_conversation("HR")
                last_interaction_time = current_time
            elif ceo_distance < interaction_distance:
                dialogue.start_conversation("CEO")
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

if __name__ == "__main__":
    main()
