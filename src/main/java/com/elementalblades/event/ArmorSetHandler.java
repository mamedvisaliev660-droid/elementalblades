package com.elementalblades.event;

import com.elementalblades.ElementalBlades;
import com.elementalblades.material.ModArmorMaterial;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.inventory.EquipmentSlotType;
import net.minecraft.item.ArmorItem;
import net.minecraft.item.Item;
import net.minecraft.potion.Effect;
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
        if (event.phase != TickEvent.Phase.END || player.level.isClientSide() || player.tickCount % 10 != 0) {
            return;
        }
        for (ModArmorMaterial material : ModArmorMaterial.values()) {
            if (!hasFullSet(player, material)) {
                continue;
            }
            switch (material) {
                case SLAYER:
                    give(player, Effects.MOVEMENT_SPEED, 0);
                    give(player, Effects.JUMP, 0);
                    break;
                case TANJIRO:
                    give(player, Effects.DAMAGE_RESISTANCE, 0);
                    give(player, Effects.MOVEMENT_SPEED, 0);
                    break;
                case ZENITSU:
                    give(player, Effects.MOVEMENT_SPEED, 1);
                    give(player, Effects.JUMP, 1);
                    break;
                case NEZUKO:
                    giveRegeneration(player);
                    give(player, Effects.DAMAGE_BOOST, 0);
                    break;
                case MITSURI:
                    give(player, Effects.DAMAGE_BOOST, 0);
                    give(player, Effects.JUMP, 1);
                    break;
            }
        }
    }

    private static void give(PlayerEntity player, Effect effect, int level) {
        player.addEffect(new EffectInstance(effect, 40, level, false, false, true));
    }

    // Регенерации нельзя постоянно сбрасывать таймер, иначе она не лечит
    private static void giveRegeneration(PlayerEntity player) {
        EffectInstance current = player.getEffect(Effects.REGENERATION);
        if (current == null || current.getDuration() <= 10) {
            player.addEffect(new EffectInstance(Effects.REGENERATION, 100, 0, false, false, true));
        }
    }

    private static boolean hasFullSet(PlayerEntity player, ModArmorMaterial material) {
        for (EquipmentSlotType slot : new EquipmentSlotType[]{EquipmentSlotType.HEAD,
                EquipmentSlotType.CHEST, EquipmentSlotType.LEGS, EquipmentSlotType.FEET}) {
            Item item = player.getItemBySlot(slot).getItem();
            if (!(item instanceof ArmorItem) || ((ArmorItem) item).getMaterial() != material) {
                return false;
            }
        }
        return true;
    }
}
