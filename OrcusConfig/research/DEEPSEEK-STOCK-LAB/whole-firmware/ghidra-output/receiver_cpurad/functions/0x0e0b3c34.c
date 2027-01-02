
void FUN_0e0b3c34(void)

{
  int iVar1;
  short *psVar2;
  uint uVar3;
  undefined4 uVar4;
  undefined4 uVar5;
  undefined4 uVar6;
  
  FUN_0e0b3ad4();
  psVar2 = DAT_0e0b3ca0;
  iVar1 = DAT_0e0b3c9c;
  (*(code *)**(undefined4 **)(DAT_0e0b3c9c + 8))(DAT_0e0b3c9c,0x116000,DAT_0e0b3ca0,0x60);
  if ((*psVar2 != 0x60) || (uVar3 = FUN_0e0bd060(psVar2,0x14,0), (ushort)psVar2[0x28] != uVar3)) {
    FUN_0e0b3b68();
  }
  psVar2 = DAT_0e0b3ca4;
  (*(code *)**(undefined4 **)(iVar1 + 8))(DAT_0e0b3c9c,DAT_0e0b3ca8,DAT_0e0b3ca4,0x10);
  if ((*psVar2 != 0x10) || (uVar3 = FUN_0e0bd060(psVar2,1,0), (ushort)psVar2[2] != uVar3)) {
    uVar4 = DAT_0e0b3cac[1];
    uVar5 = DAT_0e0b3cac[2];
    uVar6 = DAT_0e0b3cac[3];
    *(undefined4 *)psVar2 = *DAT_0e0b3cac;
    *(undefined4 *)(psVar2 + 2) = uVar4;
    *(undefined4 *)(psVar2 + 4) = uVar5;
    *(undefined4 *)(psVar2 + 6) = uVar6;
  }
  return;
}

