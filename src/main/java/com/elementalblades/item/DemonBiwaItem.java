package com.elementalblades.item;

import com.elementalblades.effect.EffectScheduler;
import com.elementalblades.effect.TickingEffect;
import com.elementalblades.util.CombatUtil;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.particles.IParticleData;
import net.minecraft.particles.ParticleTypes;
import net.minecraft.util.DamageSource;
import net.minecraft.util.SoundCategory;
import net.minecraft.util.SoundEvents;
import net.minecraft.util.math.RayTraceContext;
import net.minecraft.util.math.RayTraceResult;
import net.minecraft.util.math.vector.Vector3d;
import net.minecraft.world.server.ServerWorld;

public class DemonBiwaItem extends RelicItem {

    @Override
    protected IParticleData hitParticle() {
        return ParticleTypes.PORTAL;
    }

    @Override
    protected void castAbility(ServerWorld world, PlayerEntity player) {
        world.playSound(null, player.getX(), player.getY(), player.getZ(),
                SoundEvents.NOTE_BLOCK_BANJO, SoundCategory.PLAYERS, 3.0F, 0.6F);
        world.playSound(null, player.getX(), player.getY(), player.getZ(),
                SoundEvents.NOTE_BLOCK_GUITAR, SoundCategory.PLAYERS, 3.0F, 0.8F);

        // Сначала отталкиваем, потом телепортируемся
        for (LivingEntity target : world.getEntitiesOfClass(LivingEntity.class,
                player.getBoundingBox().inflate(6.0D, 3.0D, 6.0D),
                e -> CombatUtil.canHit(player, e))) {
            if (player.distanceTo(target) <= 6.5D && player.canSee(target)
                    && target.hurt(DamageSource.indirectMagic(player, player), 6.0F)) {
                target.knockback(2.2F, player.getX() - target.getX(), player.getZ() - target.getZ());
                target.hurtMarked = true;
            }
        }
        EffectScheduler.add(new SoundWave(world, player));
        teleport(world, player);
    }

    private void teleport(ServerWorld world, PlayerEntity player) {
        Vector3d look = player.getLookAngle();
        Vector3d dir = new Vector3d(look.x, Math.max(look.y, 0.0D), look.z).normalize();
        Vector3d eye = player.getEyePosition(1.0F);
        RayTraceResult ray = world.clip(new RayTraceContext(eye, eye.add(dir.scale(6.0D)),
                RayTraceContext.BlockMode.COLLIDER, RayTraceContext.FluidMode.NONE, player));
        double max = ray.getType() == RayTraceResult.Type.MISS
                ? 6.0D : ray.getLocation().distanceTo(eye) - 0.5D;

        for (double d = max; d > 0.5D; d -= 0.5D) {
            Vector3d offset = dir.scale(d);
            if (world.noCollision(player, player.getBoundingBox().move(offset))) {
                player.stopRiding();
                player.teleportTo(player.getX() + offset.x, player.getY() + offset.y, player.getZ() + offset.z);
                player.fallDistance = 0.0F;
                world.playSound(null, player.getX(), player.getY(), player.getZ(),
                        SoundEvents.ENDERMAN_TELEPORT, SoundCategory.PLAYERS, 1.0F, 1.0F);
                return;
            }
        }
    }

    private static class SoundWave extends TickingEffect {

        private final Vector3d center;

        SoundWave(ServerWorld world, PlayerEntity owner) {
            super(world, owner, 10);
            this.center = owner.position();
        }

        @Override
        protected boolean update(int age) {
            double radius = 1.0D + age * 0.6D;
            for (int i = 0; i < 32; i++) {
                double a = Math.PI * 2.0D * i / 32.0D;
                double x = center.x + Math.cos(a) * radius;
                double z = center.z + Math.sin(a) * radius;
                world.sendParticles(ParticleTypes.PORTAL, x, center.y + 0.8D, z, 3, 0.1D, 0.3D, 0.1D, 0.1D);
                if (i % 2 == 0) {
                    world.sendParticles(ParticleTypes.DRAGON_BREATH, x, center.y + 0.2D, z,
                            1, 0.05D, 0.05D, 0.05D, 0.0D);
                }
            }
            return true;
        }
    }
}
