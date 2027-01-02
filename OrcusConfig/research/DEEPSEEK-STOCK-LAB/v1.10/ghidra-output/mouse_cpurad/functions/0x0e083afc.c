
undefined4 FUN_0e083afc(int param_1,int param_2)

{
  uint *puVar1;
  uint uVar2;
  uint uVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  ulonglong uVar7;
  
  iVar4 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
  uVar7 = FUN_0e083116(*(undefined4 *)(param_1 + 4),*(undefined1 *)(param_2 + 0x18));
  puVar1 = (uint *)uVar7;
  uVar3 = *puVar1;
  if ((int)(uVar3 << 0x10) < 0) {
    FUN_0e08396c(param_1,param_2,0,1);
    uVar3 = *puVar1 & 0xffff7fff;
  }
  if (((*(char *)(param_2 + 0x18) < '\0') && ((*(ushort *)(param_2 + 0x1a) & 0x7ff) != 0)) &&
     ((uVar7 & 0x7f00000000) != 0)) {
    uVar2 = *(byte *)(param_2 + 0x18) & 0x7f;
    iVar5 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
    uVar3 = uVar3 & 0xfc3fffff;
    iVar6 = 1 << uVar2;
    if ((int)((uint)*(byte *)(iVar5 + 0x36a) << 0x1f) < 0) {
      if ((-iVar6 & (uint)*(ushort *)(iVar5 + 0x340)) != 0) goto LAB_0e083b88;
      *(undefined4 *)(*(int *)(*(int *)(param_1 + 4) + 0x10) + (uVar2 + 0x3f) * 4 + 4) = 0;
    }
    *(ushort *)(iVar5 + 0x340) = *(ushort *)(iVar5 + 0x340) & ~(ushort)iVar6;
  }
LAB_0e083b88:
  *puVar1 = uVar3;
  FUN_0e0830d4(*(undefined4 *)(param_1 + 4),*(undefined1 *)(param_2 + 0x18),0);
  if ((*(byte *)(param_2 + 0x19) & 3) == 1) {
    *(uint *)(iVar4 + 0x334) =
         *(uint *)(iVar4 + 0x334) &
         ~(1 << ((uint)(uVar7 >> 0x20) & 0x7f) +
                ((~(uint)*(byte *)(param_2 + 0x18) & 0xff) >> 7) * 0x10);
  }
  return 0;
}

