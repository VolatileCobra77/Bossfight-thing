
import enum
from random import Random

import pygame as pg

import Entity
import Player
import Projectile
import helpers
rand = Random()

class _actions(enum.Enum):
    IDLE = 0
    ATTACK = 1
    RELOCATE = 2
class Boss(Entity.Entity):
    def __init__(self, x:int, y:int, spriteGroup:pg.sprite.Group, maxHealth:float = 100000, baseDmg:float = 10, atkSpd:float = 1.0, moveSpd:float = 150): # type: ignore
        super().__init__(x, y, spriteGroup) # type: ignore
        self.maxHealth = maxHealth
        self.health = maxHealth
        self.baseDmg = baseDmg
        self.moveSpeed = moveSpd
        self.atkSpd = atkSpd
        self.idle_delay = 0
        self.atksInARow = 0
        self.maxAtksInARow = 3
        self.action_cooldowns:dict[_actions, float] = {
            _actions.IDLE: 1,
            _actions.ATTACK: 1,
            _actions.RELOCATE: 1
        }
        self.action:_actions = _actions.IDLE
        self.state_font = pg.font.Font(None, 24)
        self.attacks:dict[str,Entity.Attack] = {
            "smack": Entity.Attack(10, 1.0, Entity.AtkSource.BLUNT, 15), #these all invoke the default attack method from Entity.Attack.defaultAttack
            "fireball": Entity.Attack(20, 0.5, Entity.AtkSource.MAGIC, 500, lambda atk, e, ents: Projectile.spawn(self.rect.centerx, self.rect.centery, pg.Vector2(Player.global_player_pos) - pg.Vector2(self.rect.center),900, lambda tgt: Entity.Attack.defaultApply(atk, tgt, ents), ents, spriteGroup, pg.Color(204,84,0))), # spawn a projectile towards the player, invoke the default attack method uppon hitting the player if it does # type: ignore
            "slash": Entity.Attack(15, 1.5, Entity.AtkSource.SHARP, 40),
            "explode":Entity.Attack(30, 0.2, Entity.AtkSource.EXPLOSIVE, 30),
            "shotgun":Entity.Attack(15, 1.0, Entity.AtkSource.EXPLOSIVE, 500, self.shotgun_attack)
        }
        self.chosen_atk = rand.choice(list(self.attacks.keys()))
        self.newAtk = True
        self.hasReachedTgt = False
        self.relocate_tgt = pg.Vector2(rand.randint(0 + self.rect.width,100 - self.rect.width),rand.randint( 0+self.rect.height, 100 - self.rect.height))
    def shotgun_attack(self, attack:Entity.Attack, entity:Entity.Entity, entities:list[Entity.Entity]):
        vec = pg.Vector2(Player.global_player_pos) - pg.Vector2(self.rect.center)
        vec = vec.normalize()
        spread_angle = 5  # degrees
        num_projectiles = 12
        for i in range(num_projectiles):
            angle_offset = (i - num_projectiles // 2) * spread_angle
            rotated_vec = vec.rotate(angle_offset*rand.randbytes(1)[0]/255)  # Randomize the rotation slightly
            Projectile.spawn(self.rect.centerx, self.rect.centery, rotated_vec, 900, lambda tgt: Entity.Attack.defaultApply(attack, tgt, entities), entities, self.groups()[0], pg.Color(157, 217, 243)) # type: ignore
    def draw(self, surface:pg.Surface, debug_render:bool = False) -> None:
        super().draw(surface)
        if (debug_render):
            state_text = self.state_font.render(self.action.name.title(), True, (255, 255, 255))
            state_rect = state_text.get_rect(midbottom=(self.rect.centerx, self.rect.top - 5))
            surface.blit(state_text, state_rect)
            attack_text = self.state_font.render(self.chosen_atk.title(), True, (255, 255, 255))
            attack_rect = attack_text.get_rect(midbottom=(self.rect.centerx, state_rect.top - 2))
            surface.blit(attack_text, attack_rect)
            pg.draw.circle(surface, (255,0,0), self.relocate_tgt, 5)
        #override healthbar rendering
        window_size_x = pg.display.get_window_size()[0] - 30
        healthBar = pg.Surface((window_size_x,30 ))
        healthBar.fill((50, 50, 50))  # Gray color for the health bar Background
        health_render = pg.Surface((window_size_x * (self.health / self.maxHealth), 30))
        health_render.fill((255, 0, 0))  # Red color for the bar itself
        healthBar.blit(health_render, (0, 0))  
        hb_text = pg.font.Font(None, 24).render(f"Health: {helpers.number_to_unit_string(self.health)}/{helpers.number_to_unit_string(self.maxHealth)}", True, (255, 255, 255))
        hb_text_rect = hb_text.get_rect(center=(window_size_x // 2, 15))
        healthBar.blit(hb_text, hb_text_rect) #Text to show it in numbers too
        surface.blit(healthBar, (15, 30))

    def update(self, dt:float, entities:list[Entity.Entity] = []) -> None:
        if self.destroyed:
            print(f"[Boss] {self.__class__.__name__} destroyed at position {self.rect.center}")
            pg.quit()
            return
        if (self.action == _actions.IDLE):
            if (self.idle_delay <=0):
                self.action = rand.choice(list(_actions)) #Random action for now, later defined based on player proximity and health  # Implement idle behavior
                print(f"[Boss] Idle ended at {self.rect.center}; selected {self.action.name}")
                if (self.action == _actions.RELOCATE):
                    self.hasReachedTgt = True
                else:
                    self.hasReachedTgt = False
            else:
                self.idle_delay-=dt #normalize idle delay to be in seconds
        elif (self.action == _actions.ATTACK):
            if (self.newAtk):
                previous_attack = self.chosen_atk
                choice = rand.choice(list(self.attacks.keys()))
                while choice == self.chosen_atk: # dont choose the same attack twice
                    choice = rand.choice(list(self.attacks.keys()))
                self.chosen_atk = "shotgun" #force fireball for debugging
                self.newAtk = False
                print(f"[Boss] Attack choice: {previous_attack} -> {self.chosen_atk}")
                self.newAtk = False

            if (not self.hasReachedTgt):
                player_pos = Player.global_player_pos
                direction = pg.math.Vector2(player_pos) - pg.math.Vector2(self.rect.center)
                dist = direction.length()
                atk = self.attacks[self.chosen_atk]
                print(f"[Boss] Attack {self.chosen_atk}: position={self.rect.center}, player={player_pos}, distance={dist:.1f}, required={atk.required_distance}")
                if (dist > atk.required_distance):
                    #move towards the player
                    direction = direction.normalize()
                    movement:pg.math.Vector2 = direction * self.moveSpeed * dt
                    print(f"[Boss] Moving toward player: movement={movement}, new_position={(int(self.rect.centerx + movement.x), int(self.rect.centery + movement.y))}")
                    self.rect.center = (int(self.rect.centerx + movement.x), int(self.rect.centery + movement.y))
                else:
                    print(f"[Boss] In range for {self.chosen_atk}; marking target reached")
                    self.hasReachedTgt = True
                
            else:
                print(f"[Boss] Applying {self.chosen_atk} to player at {Player.global_player_pos}")
                if (pg.Vector2.distance_to(pg.math.Vector2(self.rect.center), pg.math.Vector2(Player.global_player_pos)) <= self.attacks[self.chosen_atk].required_distance):
                    print(f"[Boss] Player in range for {self.chosen_atk}; applying attack and choosing next")
                    self.attacks[self.chosen_atk].apply(Player.global_player_instance, entities)
                    self._chooseNextAction(_actions.ATTACK)
                    self.newAtk = True
                else:
                    print(f"[Boss] Player not in range for {self.chosen_atk}; attempting to relocate for attack")
                    self.hasReachedTgt = False
                

        elif (self.action == _actions.RELOCATE):
            if (self.hasReachedTgt):
                old_target = self.relocate_tgt
                self.relocate_tgt = pg.Vector2(rand.randint(0 + self.rect.width, pg.display.get_window_size()[0] - self.rect.width),rand.randint( 0+self.rect.height, pg.display.get_window_size()[1] - self.rect.height))
                print(f"[Boss] Choosing relocation target: position={self.rect.center}, old_target={old_target}, new_target={self.relocate_tgt}")
                self.hasReachedTgt = False
            direction = self.relocate_tgt - pg.math.Vector2(self.rect.center)
            #print(f"[Boss] Relocating: position={self.rect.center}, target={self.relocate_tgt}, distance={direction.length():.1f}")
            self.rect.centerx += int(direction.normalize().x * self.moveSpeed * dt)
            self.rect.centery += int(direction.normalize().y * self.moveSpeed * dt)
            #print(f"[Boss] Relocation position after movement={self.rect.center}")
            if (direction.length() <= 10):
                self.hasReachedTgt = True
                self._chooseNextAction(_actions.RELOCATE)
    def _chooseNextAction(self, prevAction:_actions):
        previous_action = self.action
        self.action = rand.choice(list(_actions))
        print(f"[Boss] Action transition after {prevAction.name}: {previous_action.name} -> {self.action.name}")
        if (self.action == _actions.IDLE):
            self.idle_delay = self.action_cooldowns[prevAction]
            print(f"[Boss] Idling for {self.idle_delay:.1f}s")
        elif (self.action == _actions.ATTACK):
            if (self.atksInARow >= self.maxAtksInARow):
                print(f"[Boss] Reached max attacks in a row ({self.atksInARow}); forcing relocation")
                self.action = _actions.RELOCATE
                self.atksInARow = 0
            else:
                self.atksInARow += 1
                print(f"[Boss] Attacks in a row: {self.atksInARow}/{self.maxAtksInARow}")