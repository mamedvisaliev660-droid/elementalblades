package com.elementalblades.item;

import com.elementalblades.effect.EffectScheduler;
import com.elementalblades.effect.TickingEffect;
import com.elementalblades.util.CombatUtil;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.particles.ParticleTypes;
import net.minecraft.potion.EffectInstance;
import net.minecraft.potion.Effects;
import net.minecraft.util.DamageSource;
import net.minecraft.util.SoundCategory;
import net.minecraft.util.SoundEvents;
import net.minecraft.world.server.ServerWorld;

import java.util.HashSet;
import java.util.Set;

public class TanjiroKatanaItem extends KatanaItem {

    public TanjiroKatanaItem() {
        super(6, -1.8F);
    }

    @Override
    protected void castAbility(ServerWorld world, PlayerEntity player) {
        player.addEffect(new EffectInstance(Effects.DAMAGE_BOOST, 100, 0));
        world.playSound(null, player.getX(), player.getY(), player.getZ(),
                SoundEvents.BLAZE_SHOOT, SoundCategory.PLAYERS, 1.0F, 0.6F);
        EffectScheduler.add(new SunRing(world, player));
    }

    @Override
    protected void spawnHitEffect(ServerWorld world, LivingEntity target) {
        double y = target.getY() + target.getBbHeight() * 0.6D;
        world.sendParticles(ParticleTypes.FLAME, target.getX(), y, target.getZ(), 30, 0.2D, 0.2D, 0.2D, 0.1D);
        world.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, target.getX(), y, target.getZ(), 10, 0.3D, 0.3D, 0.3D, 0.05D);
        world.playSound(null, target.getX(), y, target.getZ(),
                SoundEvents.PLAYER_ATTACK_SWEEP, SoundCategory.PLAYERS, 1.0F, 0.9F);
    }

    private static class SunRing extends TickingEffect {

        private final Set<Integer> hit = new HashSet<>();

        SunRing(ServerWorld world, PlayerEntity owner) {
            super(world, owner, 16);
        }

        @Override
        protected boolean update(int age) {
            double radius = Math.min(5.0D, 2.0D + age * 0.3D);
            for (int i = 0; i < 24; i++) {
                double a = Math.PI * 2.0D * i / 24.0D + age * 0.2D;
                world.sendParticles(ParticleTypes.FLAME,
                        owner.getX() + Math.cos(a) * radius, owner.getY() + 1.0D,
                        owner.getZ() + Math.sin(a) * radius, 1, 0.05D, 0.1D, 0.05D, 0.01D);
                if (i % 6 == 0) {
                    world.sendParticles(ParticleTypes.LAVA,
                            owner.getX() + Math.cos(a) * radius, owner.getY() + 0.2D,
                            owner.getZ() + Math.sin(a) * radius, 1, 0.0D, 0.0D, 0.0D, 0.0D);
                }
            }
            for (int arm = 0; arm < 3; arm++) {
                double a = age * 0.6D + arm * Math.PI * 2.0D / 3.0D;
                world.sendParticles(ParticleTypes.SOUL_FIRE_FLAME,
                        owner.getX() + Math.cos(a) * 1.5D, owner.getY() + age * 0.18D,
                        owner.getZ() + Math.sin(a) * 1.5D, 4, 0.08D, 0.08D, 0.08D, 0.01D);
            }
            for (LivingEntity target : world.getEntitiesOfClass(LivingEntity.class,
                    owner.getBoundingBox().inflate(radius, 2.0D, radius),
                    e -> CombatUtil.canHit(owner, e) && !hit.contains(e.getId()))) {
                if (owner.distanceTo(target) <= radius + 0.5D && owner.canSee(target)) {
                    hit.add(target.getId());
                    if (target.hurt(DamageSource.playerAttack(owner), 12.0F)) {
                        target.setSecondsOnFire(6);
                    }
                }
            }
            return true;
        }
    }
}
