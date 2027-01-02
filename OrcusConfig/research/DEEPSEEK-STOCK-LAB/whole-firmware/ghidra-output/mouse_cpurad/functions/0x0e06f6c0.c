
short FUN_0e06f6c0(uint param_1,undefined1 *param_2,uint param_3)

{
  short sVar1;
  undefined1 *puVar2;
  int iVar3;
  short sVar4;
  int iVar5;
  uint uVar6;
  
  if (param_2 == (undefined1 *)0x0) {
    sVar4 = 0;
  }
  else {
    iVar5 = 0;
    uVar6 = 0;
    sVar4 = 0;
    do {
      puVar2 = param_2;
      if (param_3 != 0) {
        iVar3 = iVar5 * 0x44 + DAT_0e06f728;
        sVar1 = *(short *)(iVar3 + 0x19);
        if ((sVar1 != -1) && (uVar6 = uVar6 + 1 & 0xffff, param_1 < uVar6)) {
          puVar2 = param_2 + 2;
          *param_2 = (char)((ushort)sVar1 >> 8);
          param_2[1] = (char)*(undefined2 *)(iVar3 + 0x19);
          sVar4 = sVar4 + 1;
          param_3 = param_3 - 1 & 0xffff;
        }
      }
      iVar5 = iVar5 + 1;
      FUN_0e06e6e0();
      param_2 = puVar2;
    } while (iVar5 != 0x14);
  }
  return sVar4;
}

