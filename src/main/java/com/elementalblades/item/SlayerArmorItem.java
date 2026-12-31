package com.elementalblades.item;

import com.elementalblades.material.ModArmorMaterial;
import com.elementalblades.registry.ModItemGroup;
import net.minecraft.client.util.ITooltipFlag;
import net.minecraft.inventory.EquipmentSlotType;
import net.minecraft.item.ArmorItem;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Rarity;
import net.minecraft.util.text.ITextComponent;
import net.minecraft.util.text.TextFormatting;
import net.minecraft.util.text.TranslationTextComponent;
import net.minecraft.world.World;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;

import javax.annotation.Nullable;
import java.util.List;

public class SlayerArmorItem extends ArmorItem {

    public SlayerArmorItem(EquipmentSlotType slot) {
        super(ModArmorMaterial.SLAYER, slot,
                new Item.Properties().tab(ModItemGroup.TAB).rarity(Rarity.RARE));
    }

    @Override
    @OnlyIn(Dist.CLIENT)
    public void appendHoverText(ItemStack stack, @Nullable World world,
                                List<ITextComponent> tooltip, ITooltipFlag flag) {
        tooltip.add(new TranslationTextComponent("tooltip.elementalblades.slayer_set")
                .withStyle(TextFormatting.GOLD));
    }
}
