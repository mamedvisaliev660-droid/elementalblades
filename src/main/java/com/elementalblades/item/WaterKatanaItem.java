package com.elementalblades.item;

import com.elementalblades.effect.EffectScheduler;
import com.elementalblades.effect.TickingEffect;
import com.elementalblades.util.CombatUtil;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.particles.ParticleTypes;
import net.minecraft.util.DamageSource;
import net.minecraft.util.SoundCategory;
import net.minecraft.util.SoundEvents;
import net.minecraft.util.math.vector.Vector3d;
import net.minecraft.world.server.ServerWorld;

import java.util.HashSet;
import java.util.List;
import java.util.Set;

public class WaterKatanaItem extends KatanaItem {

    public WaterKatanaItem() {
        super(4, -1.6F); // урон 9, скорость атаки 2.4
    }

    @Override
    protected void castAbility(ServerWorld world, PlayerEntity player) {
        Vector3d forward = Vector3d.directionFromRotation(0.0F, player.yRot);
        player.setDeltaMovement(forward.x * 1.4D, 0.25D, forward.z * 1.4D);
        player.hurtMarked = true; // отправить новую скорость клиенту
        player.fallDistance = 0.0F;

        world.playSound(null, player.getX(), player.getY(), player.getZ(),
                SoundEvents.TRIDENT_RIPTIDE_1, SoundCategory.PLAYERS, 1.0F, 1.2F);
        world.playSound(null, player.getX(), player.getY(), player.getZ(),
                SoundEvents.PLAYER_SPLASH_HIGH_SPEED, SoundCategory.PLAYERS, 1.0F, 1.0F);

        EffectScheduler.add(new WaterVortex(world, player));
    }

    @Override
    protected void spawnHitEffect(ServerWorld world, LivingEntity target) {
        double x = target.getX();
        double y = target.getY() + target.getBbHeight() * 0.6D;
        double z = target.getZ();

        world.sendParticles(ParticleTypes.SPLASH, x, y, z, 60, 0.4D, 0.4D, 0.4D, 0.2D);
        world.sendParticles(ParticleTypes.BUBBLE_POP, x, y, z, 20, 0.4D, 0.4D, 0.4D, 0.05D);
        world.sendParticles(ParticleTypes.CLOUD, x, y, z, 6, 0.2D, 0.2D, 0.2D, 0.05D);
        world.sendParticles(ParticleTypes.SWEEP_ATTACK, x, y, z, 1, 0.0D, 0.0D, 0.0D, 0.0D);

        world.playSound(null, x, y, z,
                SoundEvents.PLAYER_ATTACK_SWEEP, SoundCategory.PLAYERS, 1.0F, 1.3F);
        world.playSound(null, x, y, z,
                SoundEvents.PLAYER_SPLASH, SoundCategory.PLAYERS, 0.6F, 1.5F);
    }

    /** Расширяющаяся водяная дуга и двойная спираль вокруг игрока. */
    private static class WaterVortex extends TickingEffect {

        private static final int DURATION = 12;
        private static final double MAX_RADIUS = 5.0D;
        private static final float DAMAGE = 8.0F;

        private final float startYaw;
        private final Set<Integer> hitEntities = new HashSet<>();

        WaterVortex(ServerWorld world, PlayerEntity owner) {
            super(world, owner, DURATION);
            this.startYaw = owner.yRot;
        }

        @Override
        protected boolean update(int age) {
            double progress = (age + 1) / (double) DURATION;
            double radius = 1.5D + (MAX_RADIUS - 1.5D) * progress;

            spawnArc(age, radius);
            spawnSpiral(age, progress, radius);
            damageNearby(radius);
            return true;
        }

        /** Горизонтальный взмах: сектор 300 градусов, по кусочку за тик. */
        private void spawnArc(int age, double radius) {
            int sweepTicks = 8;
            if (age >= sweepTicks) {
                return;
            }
            double sweep = 300.0D;
            double from = startYaw - sweep / 2.0D + sweep * age / sweepTicks;
            double step = sweep / sweepTicks / 10.0D;

            for (int i = 0; i < 10; i++) {
                double angle = Math.toRadians(from + step * i);
                for (int layer = 0; layer < 3; layer++) {
                    double r = radius - layer * 0.35D;
                    double x = owner.getX() - Math.sin(angle) * r;
                    double z = owner.getZ() + Math.cos(angle) * r;
                    double y = owner.getY() + 1.0D + Math.sin(angle * 2.0D) * 0.15D;

                    world.sendParticles(ParticleTypes.SPLASH, x, y, z, 4, 0.1D, 0.1D, 0.1D, 0.1D);
                    world.sendParticles(ParticleTypes.BUBBLE_POP, x, y, z, 1, 0.05D, 0.05D, 0.05D, 0.0D);
                    // BUBBLE виден только под водой
                    world.sendParticles(ParticleTypes.BUBBLE, x, y, z, 1, 0.1D, 0.1D, 0.1D, 0.0D);
                }
                if (i % 3 == 0) {
                    world.sendParticles(ParticleTypes.CLOUD,
                            owner.getX() - Math.sin(angle) * radius,
                            owner.getY() + 1.0D,
                            owner.getZ() + Math.cos(angle) * radius,
                            1, 0.0D, 0.0D, 0.0D, 0.01D);
                }
            }
        }

        /** Две нити спирали, поднимающиеся вверх. */
        private void spawnSpiral(int age, double progress, double radius) {
            for (int arm = 0; arm < 2; arm++) {
                for (int i = 0; i < 6; i++) {
                    double part = (age + i / 6.0D) / DURATION;
                    double angle = part * Math.PI * 4.0D + arm * Math.PI;
                    double r = radius * 0.6D;
                    double x = owner.getX() + Math.cos(angle) * r;
                    double z = owner.getZ() + Math.sin(angle) * r;
                    double y = owner.getY() + 0.1D + progress * 2.2D;

                    world.sendParticles(ParticleTypes.SPLASH, x, y, z, 3, 0.05D, 0.05D, 0.05D, 0.0D);
                    world.sendParticles(ParticleTypes.DOLPHIN, x, y, z, 1, 0.0D, 0.0D, 0.0D, 0.0D);
                }
            }
        }

        private void damageNearby(double radius) {
            List<LivingEntity> targets = world.getEntitiesOfClass(LivingEntity.class,
                    owner.getBoundingBox().inflate(radius, 1.5D, radius),
                    e -> CombatUtil.canHit(owner, e) && !hitEntities.contains(e.getId()));

            for (LivingEntity target : targets) {
                double dx = owner.getX() - target.getX();
                double dz = owner.getZ() - target.getZ();
                double reach = radius + target.getBbWidth() / 2.0D;
                if (dx * dx + dz * dz > reach * reach || !owner.canSee(target)) {
                    continue;
                }
                hitEntities.add(target.getId());
                if (target.hurt(DamageSource.playerAttack(owner), DAMAGE)) {
                    target.knockback(1.2F, dx, dz);
                    target.hurtMarked = true;
                }
            }
        }
    }
}
