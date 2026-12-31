package com.elementalblades.event;

import com.elementalblades.ElementalBlades;
import com.elementalblades.registry.ModItems;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.inventory.EquipmentSlotType;
import net.minecraft.potion.EffectInstance;
import net.minecraft.potion.Effects;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

@Mod.EventBusSubscriber(modid = ElementalBlades.MOD_ID)
public final class ArmorSetHandler {

    private ArmorSetHandler() {
    }

    @SubscribeEvent
    public static void onPlayerTick(TickEvent.PlayerTickEvent event) {
        PlayerEntity player = event.player;
        if (event.phase != TickEvent.Phase.END || player.level.isClientSide()
                || player.tickCount % 10 != 0 || !hasFullSet(player)) {
            return;
        }
        player.addEffect(new EffectInstance(Effects.MOVEMENT_SPEED, 40, 0, false, false, true));
        player.addEffect(new EffectInstance(Effects.JUMP, 40, 0, false, false, true));
    }

    private static boolean hasFullSet(PlayerEntity player) {
        return player.getItemBySlot(EquipmentSlotType.HEAD).getItem() == ModItems.SLAYER_HELMET.get()
                && player.getItemBySlot(EquipmentSlotType.CHEST).getItem() == ModItems.SLAYER_CHESTPLATE.get()
                && player.getItemBySlot(EquipmentSlotType.LEGS).getItem() == ModItems.SLAYER_LEGGINGS.get()
                && player.getItemBySlot(EquipmentSlotType.FEET).getItem() == ModItems.SLAYER_BOOTS.get();
    }
}
