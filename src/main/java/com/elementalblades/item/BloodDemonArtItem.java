package com.elementalblades.item;

import com.elementalblades.effect.EffectScheduler;
import com.elementalblades.effect.TickingEffect;
import com.elementalblades.util.CombatUtil;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.particles.IParticleData;
import net.minecraft.particles.ParticleTypes;
import net.minecraft.particles.RedstoneParticleData;
import net.minecraft.util.DamageSource;
import net.minecraft.util.SoundCategory;
import net.minecraft.util.SoundEvents;
import net.minecraft.util.math.AxisAlignedBB;
import net.minecraft.util.math.RayTraceContext;
import net.minecraft.util.math.RayTraceResult;
import net.minecraft.util.math.vector.Vector3d;
import net.minecraft.world.server.ServerWorld;

import java.util.HashSet;
import java.util.Set;

public class BloodDemonArtItem extends RelicItem {

    private static final RedstoneParticleData BLOOD = new RedstoneParticleData(0.55F, 0.0F, 0.02F, 1.3F);

    @Override
    protected IParticleData hitParticle() {
        return BLOOD;
    }

    @Override
    protected void castAbility(ServerWorld world, PlayerEntity player) {
        world.playSound(null, player.getX(), player.getY(), player.getZ(),
                SoundEvents.WITHER_SHOOT, SoundCategory.PLAYERS, 0.6F, 1.6F);
        EffectScheduler.add(new BloodThreads(world, player));
    }

    private static class BloodThreads extends TickingEffect {

        private final Vector3d[] tips = new Vector3d[5];
        private final Vector3d[] directions = new Vector3d[5];
        private final Set<Integer> hit = new HashSet<>();

        BloodThreads(ServerWorld world, PlayerEntity owner) {
            super(world, owner, 10);
            for (int i = 0; i < 5; i++) {
                directions[i] = Vector3d.directionFromRotation(owner.xRot, owner.yRot + (i - 2) * 9.0F);
                tips[i] = owner.getEyePosition(1.0F).add(0.0D, -0.3D, 0.0D);
            }
        }

        @Override
        protected boolean update(int age) {
            for (int i = 0; i < 5; i++) {
                if (tips[i] == null) {
                    continue; // нить уже упёрлась в стену
                }
                Vector3d from = tips[i];
                Vector3d to = from.add(directions[i].scale(1.4D));
                if (world.clip(new RayTraceContext(from, to, RayTraceContext.BlockMode.COLLIDER,
                        RayTraceContext.FluidMode.NONE, owner)).getType() != RayTraceResult.Type.MISS) {
                    tips[i] = null;
                    continue;
                }
                for (int step = 1; step <= 5; step++) {
                    Vector3d p = from.add(directions[i].scale(step * 0.28D));
                    world.sendParticles(BLOOD, p.x, p.y, p.z, 1, 0.0D, 0.0D, 0.0D, 0.0D);
                }
                world.sendParticles(ParticleTypes.CRIMSON_SPORE, to.x, to.y, to.z, 3, 0.2D, 0.2D, 0.2D, 0.0D);
                damage(from, to);
                tips[i] = to;
            }
            return true;
        }

        private void damage(Vector3d from, Vector3d to) {
            for (LivingEntity target : world.getEntitiesOfClass(LivingEntity.class,
                    new AxisAlignedBB(from, to).inflate(1.0D),
                    e -> CombatUtil.canHit(owner, e) && !hit.contains(e.getId()))) {
                AxisAlignedBB box = target.getBoundingBox().inflate(0.4D);
                if (!box.contains(from) && !box.clip(from, to).isPresent()) {
                    continue;
                }
                hit.add(target.getId());
                if (target.hurt(DamageSource.indirectMagic(owner, owner), 10.0F)) {
                    target.setSecondsOnFire(4);
                    double y = target.getY() + target.getBbHeight() * 0.5D;
                    // Только визуальный взрыв, блоки целы
                    world.sendParticles(ParticleTypes.EXPLOSION, target.getX(), y, target.getZ(),
                            1, 0.0D, 0.0D, 0.0D, 0.0D);
                    world.playSound(null, target.getX(), y, target.getZ(),
                            SoundEvents.GENERIC_EXPLODE, SoundCategory.PLAYERS, 0.5F, 1.4F);
                }
            }
        }
    }
}
