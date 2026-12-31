package com.elementalblades.material;

import com.elementalblades.ElementalBlades;
import net.minecraft.inventory.EquipmentSlotType;
import net.minecraft.item.IArmorMaterial;
import net.minecraft.item.Items;
import net.minecraft.item.crafting.Ingredient;
import net.minecraft.util.SoundEvent;
import net.minecraft.util.SoundEvents;

import java.util.Locale;

public enum ModArmorMaterial implements IArmorMaterial {
    SLAYER, TANJIRO, ZENITSU, NEZUKO, MITSURI;

    private static final int[] DURABILITY = {429, 495, 528, 363};
    private static final int[] DEFENSE = {3, 6, 7, 3};

    @Override
    public int getDurabilityForSlot(EquipmentSlotType slot) {
        return DURABILITY[slot.getIndex()];
    }

    @Override
    public int getDefenseForSlot(EquipmentSlotType slot) {
        return DEFENSE[slot.getIndex()];
    }

    @Override
    public int getEnchantmentValue() {
        return 18;
    }

    @Override
    public SoundEvent getEquipSound() {
        return SoundEvents.ARMOR_EQUIP_LEATHER;
    }

    @Override
    public Ingredient getRepairIngredient() {
        return Ingredient.of(Items.LEATHER);
    }

    @Override
    public String getName() {
        return ElementalBlades.MOD_ID + ":" + name().toLowerCase(Locale.ROOT);
    }

    @Override
    public float getToughness() {
        return 2.0F;
    }

    @Override
    public float getKnockbackResistance() {
        return 0.0F;
    }
}
