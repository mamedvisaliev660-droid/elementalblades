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
import net.minecraft.util.math.AxisAlignedBB;
import net.minecraft.util.math.RayTraceContext;
import net.minecraft.util.math.RayTraceResult;
import net.minecraft.util.math.vector.Vector3d;
import net.minecraft.world.server.ServerWorld;

import java.util.HashSet;
import java.util.List;
import java.util.Set;

public class FlameKatanaItem extends KatanaItem {

    public FlameKatanaItem() {
        super(5, -2.0F); // урон 10, скорость атаки 2.0
    }

    @Override
    protected void castAbility(ServerWorld world, PlayerEntity player) {
        Vector3d look = player.getLookAngle();
        player.setDeltaMovement(player.getDeltaMovement().add(-look.x * 0.3D, 0.05D, -look.z * 0.3D));
        player.hurtMarked = true; // небольшая отдача

        world.playSound(null, player.getX(), player.getY(), player.getZ(),
                SoundEvents.BLAZE_SHOOT, SoundCategory.PLAYERS, 1.0F, 0.8F);
        world.playSound(null, player.getX(), player.getY(), player.getZ(),
                SoundEvents.FIRECHARGE_USE, SoundCategory.PLAYERS, 1.0F, 0.7F);

        EffectScheduler.add(new FlameWave(world, player));
    }

    @Override
    protected void spawnHitEffect(ServerWorld world, LivingEntity target) {
        double x = target.getX();
        double y = target.getY() + target.getBbHeight() * 0.6D;
        double z = target.getZ();

        world.sendParticles(ParticleTypes.FLAME, x, y, z, 40, 0.2D, 0.2D, 0.2D, 0.12D);
        world.sendParticles(ParticleTypes.LAVA, x, y, z, 8, 0.3D, 0.3D, 0.3D, 0.0D);
        world.sendParticles(ParticleTypes.SMOKE, x, y, z, 15, 0.3D, 0.3D, 0.3D, 0.02D);
        world.sendParticles(ParticleTypes.SWEEP_ATTACK, x, y, z, 1, 0.0D, 0.0D, 0.0D, 0.0D);

        world.playSound(null, x, y, z,
                SoundEvents.PLAYER_ATTACK_SWEEP, SoundCategory.PLAYERS, 1.0F, 0.8F);
        world.playSound(null, x, y, z,
                SoundEvents.FIRECHARGE_USE, SoundCategory.PLAYERS, 0.5F, 1.5F);
    }

    /** Летящий огненный полумесяц. */
    private static class FlameWave extends TickingEffect {

        private static final int DURATION = 14;
        private static final double SPEED = 1.1D;
        private static final double CURVE = 1.4D;
        private static final float DAMAGE = 9.0F;
        private static final int FIRE_SECONDS = 5;

        private final Vector3d direction;
        private final Vector3d right;
        private final Vector3d up;
        private final Set<Integer> hitEntities = new HashSet<>();
        private Vector3d center;

        FlameWave(ServerWorld world, PlayerEntity owner) {
            super(world, owner, DURATION);
            this.direction = owner.getLookAngle().normalize();
            double yaw = Math.toRadians(owner.yRot);
            this.right = new Vector3d(-Math.cos(yaw), 0.0D, -Math.sin(yaw));
            this.up = right.cross(direction).normalize();
            this.center = new Vector3d(owner.getX(), owner.getEyeY() - 0.4D, owner.getZ());
        }

        @Override
        protected boolean update(int age) {
            Vector3d next = center.add(direction.scale(SPEED));

            // Волна гаснет о стену
            if (world.clip(new RayTraceContext(center, next, RayTraceContext.BlockMode.COLLIDER,
                    RayTraceContext.FluidMode.NONE, owner)).getType() != RayTraceResult.Type.MISS) {
                world.sendParticles(ParticleTypes.LAVA, center.x, center.y, center.z,
                        12, 0.5D, 0.5D, 0.5D, 0.0D);
                world.sendParticles(ParticleTypes.LARGE_SMOKE, center.x, center.y, center.z,
                        15, 0.5D, 0.5D, 0.5D, 0.02D);
                return false;
            }
            center = next;

            double halfWidth = 1.2D + 1.6D * age / DURATION;
            spawnCrescent(halfWidth);
            damageInWave(halfWidth);
            return true;
        }

        private void spawnCrescent(double halfWidth) {
            int points = 24;
            for (int i = 0; i <= points; i++) {
                double s = -1.0D + 2.0D * i / points; // от -1 до 1
                Vector3d point = center
                        .add(right.scale(s * halfWidth))
                        .add(direction.scale(-s * s * CURVE))
                        .add(up.scale(s * 0.25D));

                // Толщина лезвия: максимальна в середине
                int layers = 1 + (int) Math.round((1.0D - Math.abs(s)) * 2.0D);
                for (int layer = 0; layer < layers; layer++) {
                    Vector3d p = point.add(direction.scale(-layer * 0.25D));
                    world.sendParticles(ParticleTypes.FLAME, p.x, p.y, p.z,
                            2, 0.05D, 0.08D, 0.05D, 0.01D);
                }
                if (i % 4 == 0) {
                    Vector3d tail = point.add(direction.scale(-0.8D));
                    world.sendParticles(ParticleTypes.SMOKE, tail.x, tail.y, tail.z,
                            2, 0.1D, 0.1D, 0.1D, 0.01D);
                }
                if (i % 8 == 0) {
                    world.sendParticles(ParticleTypes.LAVA, point.x, point.y, point.z,
                            1, 0.0D, 0.0D, 0.0D, 0.0D);
                }
            }
        }

        private void damageInWave(double halfWidth) {
            double range = halfWidth + 2.0D;
            AxisAlignedBB area = new AxisAlignedBB(
                    center.x - range, center.y - range, center.z - range,
                    center.x + range, center.y + range, center.z + range);

            List<LivingEntity> targets = world.getEntitiesOfClass(LivingEntity.class, area,
                    e -> CombatUtil.canHit(owner, e) && !hitEntities.contains(e.getId()));

            for (LivingEntity target : targets) {
                // Переводим позицию цели в систему координат волны
                Vector3d rel = new Vector3d(target.getX(),
                        target.getY() + target.getBbHeight() / 2.0D,
                        target.getZ()).subtract(center);
                double side = rel.dot(right);
                double front = rel.dot(direction);
                double height = rel.dot(up);
                double halfTarget = target.getBbWidth() / 2.0D;

                double s = side / halfWidth;
                if (Math.abs(side) > halfWidth + halfTarget
                        || Math.abs(front + s * s * CURVE) > 1.0D + halfTarget
                        || Math.abs(height) > 0.8D + target.getBbHeight() / 2.0D
                        || !owner.canSee(target)) {
                    continue;
                }
                hitEntities.add(target.getId());
                if (target.hurt(DamageSource.playerAttack(owner), DAMAGE)) {
                    target.setSecondsOnFire(FIRE_SECONDS);
                }
            }
        }
    }
}
