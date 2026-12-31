package com.elementalblades.effect;

import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.world.server.ServerWorld;

/** Серверная анимация, растянутая на несколько тиков. */
public abstract class TickingEffect {

    protected final ServerWorld world;
    protected final PlayerEntity owner;
    private final int duration;
    private int age;

    protected TickingEffect(ServerWorld world, PlayerEntity owner, int duration) {
        this.world = world;
        this.owner = owner;
        this.duration = duration;
    }

    /** @return false, чтобы закончить эффект досрочно */
    protected abstract boolean update(int age);

    final boolean tick() {
        if (!owner.isAlive() || owner.level != world) {
            return false;
        }
        boolean keep = update(age);
        age++;
        return keep && age < duration;
    }
}
