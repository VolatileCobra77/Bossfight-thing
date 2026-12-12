#Nathan Fransham: Bossfight assignment
#This is my bossfight, No AI tools were used, with the exception of adding a few print statements to places. I tripple checked before I accepted its changes (I use VSCode as my IDE so it lets me preview changes)
#and it only added print statements, no logic anywhere was written by AI, nor was any of the fancy if statement and lambda functions. I asked to use python so I could use those because they make my life easier
#The whole system is modular, Items can be added in the Item.py file, just follow the instructions there. Different enemies can be added by creating a subclass of the Entity.Entity class and implementing their logic there.
#All items and entities are loaded from ./assets
#Controls:
# Up, Down, Left, And Right arrows move the player
# Space dashes (Dashing provides a 1sec damage immunity)
# F to pickup/drop items
# Mouse to aim, click to shoot

# The program will just exit if you die. This is not a bug, its intended
# The boss has 100k HP, good luck!
import traceback

import pygame as pg

import Entity
import Item
#from boss import Boss
from Player import Player
import Projectile
pg.init()

entities:list[Entity.Entity] = []
#Projectile.spawn(400, 100, pg.Vector2(-1, 0), 300, lambda tgt: Entity.Attack.defaultApply(Entity.Attack(50, 0.5, Entity.AtkSource.MAGIC, 1000), tgt))
debug_font = pg.font.Font(None, 24)
foreground_sprites = pg.sprite.Group() # type: ignore
background_sprites = pg.sprite.Group() # type: ignore
midground_sprites = pg.sprite.Group() # type: ignore
debug = True
rand = Entity.rnd
if __name__ == "__main__": #check to make sure its not an import of main causing this to excecute
    #boss = Boss(400, 100, foreground_sprites)
    player = Player(100, 100, foreground_sprites)

    window = pg.display.set_mode((800, 600))
    pg.display.set_caption("Bossfight")
    Projectile.spawn(400, 100, pg.Vector2(1, 1), 0, lambda tgt:Entity.Attack.defaultApply(Entity.Attack(50, 0.5, Entity.AtkSource.MAGIC, 1000), tgt, entities), entities, isPlayer=False ) # type: ignore


   # entities.append(boss)
    entities.append(player)
    Item.spawn(500, 500, entities, Item.ItemType.WEAPON, foreground_sprites) # type: ignore
    while True:
        window.fill((0, 0, 0))  # Clear the screen with black

        dt = pg.time.Clock().tick(60) /1000.0  # Delta time in seconds
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                exit()


        # Update and draw game objects here
        toRemove:list[Entity.Entity] = []
        for i in range(0, len(entities)):
            try:
                entity = entities[i];
                entity.update(dt, entities)
                entity.draw(window, debug) #delegate to debug drawing and setting up for foreground, midground and background drawing
                if (entity.destroyed):
                    toRemove.append(entity)
                    background_sprites.remove(entity) # type: ignore
                    foreground_sprites.remove(entity) # type: ignore
                    midground_sprites.remove(entity) # type: ignore
            except Exception as e:
                print(f"[Error] Exception during entity update/draw: {e.with_traceback(None)}. Index was {i}, Entity: {entity.__class__.__name__}") # type: ignore
                traceback.print_exc()
                continue #keep going through the loop if it errors out
        for entity in toRemove:
            entities.remove(entity)
        # Decide to spawn an item

        background_sprites.draw(window)
        midground_sprites.draw(window)
        foreground_sprites.draw(window)
        if (pg.time.get_ticks() % 5000 < 16):  # Every 5 seconds
            pass
            #print("[Main] Spawning a new item.")
            #Item.spawn(rand.randint(0, 800), rand.randint(0, 600), entities, Item.ItemType.WEAPON, foreground_sprites) # type: ignore
        if debug:
            fps_text = debug_font.render(str(1/dt), False, (0,255,0))
            fps_rect = fps_text.get_rect(topleft=(10, 10))
            window.blit(fps_text,fps_rect)
        pg.display.flip()  # Update the display