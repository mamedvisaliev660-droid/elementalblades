package com.elementalblades.registry;

import com.elementalblades.ElementalBlades;
import com.elementalblades.item.*;
import com.elementalblades.material.ModArmorMaterial;
import net.minecraft.inventory.EquipmentSlotType;
import net.minecraft.item.Item;
import net.minecraftforge.fml.RegistryObject;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.Locale;

public final class ModItems {

    public static final DeferredRegister<Item> ITEMS =
            DeferredRegister.create(ForgeRegistries.ITEMS, ElementalBlades.MOD_ID);

    public static final RegistryObject<Item> WATER_KATANA = ITEMS.register("water_katana", WaterKatanaItem::new);
    public static final RegistryObject<Item> FLAME_KATANA = ITEMS.register("flame_katana", FlameKatanaItem::new);
    public static final RegistryObject<Item> TANJIRO_KATANA = ITEMS.register("tanjiro_katana", TanjiroKatanaItem::new);
    public static final RegistryObject<Item> LOVE_KATANA = ITEMS.register("love_katana", LoveKatanaItem::new);
    public static final RegistryObject<Item> DEMON_BIWA = ITEMS.register("demon_biwa", DemonBiwaItem::new);
    public static final RegistryObject<Item> BLOOD_ART = ITEMS.register("blood_demon_art", BloodDemonArtItem::new);

    static {
        for (ModArmorMaterial material : ModArmorMaterial.values()) {
            String set = material.name().toLowerCase(Locale.ROOT);
            armor(set + "_helmet", material, EquipmentSlotType.HEAD);
            armor(set + "_chestplate", material, EquipmentSlotType.CHEST);
            armor(set + "_leggings", material, EquipmentSlotType.LEGS);
            armor(set + "_boots", material, EquipmentSlotType.FEET);
        }
    }

    private static void armor(String name, ModArmorMaterial material, EquipmentSlotType slot) {
        ITEMS.register(name, () -> new HeroArmorItem(material, slot));
    }

    private ModItems() {
    }
}
