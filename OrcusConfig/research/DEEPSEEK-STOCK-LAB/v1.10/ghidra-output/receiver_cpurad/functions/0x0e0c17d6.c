
undefined4 FUN_0e0c17d6(int param_1,undefined4 param_2,undefined4 *param_3)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 *puVar3;
  
  puVar3 = *(undefined4 **)(param_1 + 4);
  iVar1 = FUN_0e0c173e(puVar3);
  if (iVar1 == 0) {
    uVar2 = 0xffffffea;
  }
  else {
    uVar2 = 0;
    *param_3 = *puVar3;
    *(ushort *)(param_3 + 1) =
         ~((ushort)~(ushort)(((uint)*(ushort *)(puVar3 + 1) << 0x11) >> 0x10) >> 1);
  }
  return uVar2;
}

