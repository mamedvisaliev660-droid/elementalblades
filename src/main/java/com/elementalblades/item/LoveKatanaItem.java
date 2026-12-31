package com.elementalblades.item;

import com.elementalblades.effect.EffectScheduler;
import com.elementalblades.effect.TickingEffect;
import com.elementalblades.util.CombatUtil;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.particles.ParticleTypes;
import net.minecraft.particles.RedstoneParticleData;
import net.minecraft.util.DamageSource;
import net.minecraft.util.SoundCategory;
import net.minecraft.util.SoundEvents;
import net.minecraft.util.math.vector.Vector3d;
import net.minecraft.world.server.ServerWorld;

public class LoveKatanaItem extends KatanaItem {

    private static final RedstoneParticleData PINK = new RedstoneParticleData(1.0F, 0.4F, 0.7F, 1.4F);
    private static final RedstoneParticleData RED = new RedstoneParticleData(1.0F, 0.1F, 0.25F, 1.2F);

    public LoveKatanaItem() {
        super(4, -1.3F);
    }

    @Override
    protected void castAbility(ServerWorld world, PlayerEntity player) {
        world.playSound(null, player.getX(), player.getY(), player.getZ(),
                SoundEvents.NOTE_BLOCK_CHIME, SoundCategory.PLAYERS, 2.0F, 1.4F);
        EffectScheduler.add(new LoveRibbon(world, player));
    }

    @Override
    protected void spawnHitEffect(ServerWorld world, LivingEntity target) {
        double y = target.getY() + target.getBbHeight() * 0.6D;
        world.sendParticles(PINK, target.getX(), y, target.getZ(), 30, 0.4D, 0.4D, 0.4D, 0.0D);
        world.sendParticles(ParticleTypes.HEART, target.getX(), y, target.getZ(), 5, 0.4D, 0.4D, 0.4D, 0.0D);
        world.playSound(null, target.getX(), y, target.getZ(),
                SoundEvents.PLAYER_ATTACK_SWEEP, SoundCategory.PLAYERS, 1.0F, 1.6F);
    }

    private static class LoveRibbon extends TickingEffect {

        private final Vector3d origin;
        private final Vector3d forward;
        private final Vector3d right;

        LoveRibbon(ServerWorld world, PlayerEntity owner) {
            super(world, owner, 16);
            this.origin = owner.position().add(0.0D, 1.0D, 0.0D);
            this.forward = Vector3d.directionFromRotation(0.0F, owner.yRot);
            this.right = new Vector3d(-forward.z, 0.0D, forward.x);
        }

        @Override
        protected boolean update(int age) {
            double distance = 1.0D + age * 0.45D;
            for (int i = -12; i <= 12; i++) {
                double s = i / 12.0D;
                Vector3d p = origin
                        .add(forward.scale(distance - s * s * 1.5D))
                        .add(right.scale(s * 3.5D))
                        .add(0.0D, Math.sin(s * 7.0D + age) * 0.6D, 0.0D);
                world.sendParticles(i % 3 == 0 ? RED : PINK, p.x, p.y, p.z, 2, 0.08D, 0.08D, 0.08D, 0.0D);
                if (i % 8 == 0) {
                    world.sendParticles(ParticleTypes.HEART, p.x, p.y, p.z, 1, 0.0D, 0.0D, 0.0D, 0.0D);
                }
            }
            if (age % 5 == 2) {
                strike(age == 2);
            }
            return true;
        }

        private void strike(boolean lift) {
            for (LivingEntity target : world.getEntitiesOfClass(LivingEntity.class,
                    owner.getBoundingBox().inflate(8.0D, 4.0D, 8.0D),
                    e -> CombatUtil.canHit(owner, e))) {
                Vector3d rel = target.position().subtract(owner.position());
                Vector3d flat = new Vector3d(rel.x, 0.0D, rel.z);
                if (flat.length() > 8.0D || flat.normalize().dot(forward) < 0.4D || !owner.canSee(target)) {
                    continue;
                }
                target.invulnerableTime = 0; // серия быстрых ударов
                if (target.hurt(DamageSource.playerAttack(owner), 4.0F)) {
                    if (lift) {
                        target.setDeltaMovement(0.0D, 0.85D, 0.0D);
                        target.hurtMarked = true;
                    }
                    spawnSpark(target);
                }
            }
        }

        private void spawnSpark(LivingEntity target) {
            world.sendParticles(ParticleTypes.SWEEP_ATTACK, target.getX(),
                    target.getY() + target.getBbHeight() * 0.5D, target.getZ(),
                    1, 0.0D, 0.0D, 0.0D, 0.0D);
        }
    }
}
