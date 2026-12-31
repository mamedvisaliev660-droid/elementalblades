package com.elementalblades.util;

import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.item.ArmorStandEntity;
import net.minecraft.entity.passive.TameableEntity;
import net.minecraft.entity.player.PlayerEntity;

public final class CombatUtil {

    private CombatUtil() {
    }

    /** Не задеваем себя, союзников, своих питомцев и стойки для брони. */
    public static boolean canHit(PlayerEntity owner, LivingEntity target) {
        if (target == owner || !target.isAlive() || target.isSpectator()) {
            return false;
        }
        if (target instanceof ArmorStandEntity || owner.isAlliedTo(target)) {
            return false;
        }
        if (target instanceof TameableEntity && ((TameableEntity) target).isOwnedBy(owner)) {
            return false;
        }
        return !(target instanceof PlayerEntity) || owner.canHarmPlayer((PlayerEntity) target);
    }
}
