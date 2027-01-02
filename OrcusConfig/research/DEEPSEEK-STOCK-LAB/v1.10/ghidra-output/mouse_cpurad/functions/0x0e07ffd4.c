
undefined4 FUN_0e07ffd4(int param_1)

{
  byte *pbVar1;
  undefined4 uVar2;
  uint uVar3;
  
  uVar2 = 0;
  if (param_1 != 0) {
    pbVar1 = (byte *)(param_1 + 6);
    if (*pbVar1 - 1 < 5) {
      uVar3 = 0;
      do {
        if (((0xfa < *(ushort *)(param_1 + 8)) || (0x316 < (ushort)(*(short *)(param_1 + 10) - 10U))
            ) || ((uVar3 != 0 && (*(ushort *)(param_1 + 8) <= *(ushort *)(param_1 + 4)))))
        goto LAB_0e08000c;
        uVar3 = uVar3 + 1;
        param_1 = param_1 + 4;
      } while (uVar3 < *pbVar1);
      uVar2 = 1;
    }
    else {
LAB_0e08000c:
      uVar2 = 0;
    }
  }
  return uVar2;
}

