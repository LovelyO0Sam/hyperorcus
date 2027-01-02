
void FUN_0e0b3b68(void)

{
  int iVar1;
  undefined1 *puVar2;
  undefined4 *puVar3;
  undefined4 *puVar4;
  undefined4 *puVar5;
  undefined4 uVar6;
  undefined4 uVar7;
  undefined4 *puVar8;
  undefined4 uVar9;
  undefined4 uStack_7e;
  undefined2 local_7a [8];
  undefined1 auStack_6a [6];
  undefined4 uStack_64;
  undefined4 uStack_60;
  undefined4 uStack_5c;
  undefined4 local_58;
  undefined4 uStack_54;
  undefined4 uStack_50;
  undefined4 uStack_4c;
  
  iVar1 = DAT_0e0b3c24;
  puVar4 = &uStack_7e;
  puVar8 = DAT_0e0b3c20;
  do {
    puVar5 = puVar8 + 1;
    puVar3 = puVar4 + 1;
    *puVar4 = *puVar8;
    puVar4 = puVar3;
    puVar8 = puVar5;
  } while (puVar5 != DAT_0e0b3c20 + 5);
  *(undefined2 *)puVar3 = *(undefined2 *)puVar5;
  uVar6 = *(undefined4 *)(DAT_0e0b3c24 + 6);
  uVar7 = *(undefined4 *)(DAT_0e0b3c24 + 10);
  auStack_6a._2_4_ = *(undefined4 *)(DAT_0e0b3c24 + 0x28);
  uStack_64 = *(undefined4 *)(DAT_0e0b3c24 + 0x2c);
  uStack_60 = *(undefined4 *)(DAT_0e0b3c24 + 0x30);
  uStack_5c = *(undefined4 *)(DAT_0e0b3c24 + 0x34);
  local_58 = *(undefined4 *)(DAT_0e0b3c24 + 0x38);
  uStack_54 = *(undefined4 *)(DAT_0e0b3c24 + 0x3c);
  uStack_50 = *(undefined4 *)(DAT_0e0b3c24 + 0x40);
  uStack_4c = *(undefined4 *)(DAT_0e0b3c24 + 0x44);
  uVar9 = *(undefined4 *)(DAT_0e0b3c24 + 0xe);
  FUN_0e0c27fa(DAT_0e0b3c24,DAT_0e0b3c28,0x60);
  puVar4 = (undefined4 *)(iVar1 + 0x12);
  puVar8 = &uStack_7e;
  do {
    puVar5 = puVar8 + 1;
    puVar3 = puVar4 + 1;
    *puVar4 = *puVar8;
    puVar4 = puVar3;
    puVar8 = puVar5;
  } while (puVar5 != (undefined4 *)auStack_6a);
  *(undefined2 *)puVar3 = *(undefined2 *)puVar5;
  puVar4 = DAT_0e0b3c2c;
  *(undefined4 *)(iVar1 + 6) = uVar6;
  *(undefined4 *)(iVar1 + 10) = uVar7;
  *puVar4 = auStack_6a._2_4_;
  puVar4[1] = uStack_64;
  puVar4[2] = uStack_60;
  puVar4[3] = uStack_5c;
  puVar4[4] = local_58;
  puVar4[5] = uStack_54;
  puVar4[6] = uStack_50;
  puVar4[7] = uStack_4c;
  puVar2 = DAT_0e0b3c30;
  *(undefined4 *)(iVar1 + 0xe) = uVar9;
  *puVar2 = 1;
  FUN_0e0bbaf8(DAT_0e0b3940 + -0xb0,DAT_0e0b3940,0x3f,0);
  return;
}

