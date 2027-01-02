
undefined4 FUN_0e06f46c(undefined2 param_1,uint param_2)

{
  int iVar1;
  undefined2 uVar2;
  int iVar3;
  uint uVar4;
  uint uVar5;
  int iVar6;
  
  iVar1 = DAT_0e06f56c;
  if (param_2 < *(uint *)(DAT_0e06f56c + 4)) {
    iVar3 = FUN_0e06f428(param_2);
    if (iVar3 != 0) {
      uVar4 = 0;
      do {
        if (*(short *)(uVar4 * 0x44 + iVar1 + 0x19) == -1) {
          uVar4 = uVar4 & 0xffff;
          break;
        }
        uVar4 = uVar4 + 1;
        FUN_0e06e704();
      } while (uVar4 != 0x14);
      iVar6 = iVar1 + uVar4 * 0x44;
      *(undefined2 *)(iVar6 + 0x19) = param_1;
      *(uint *)(iVar6 + 0x1b) = param_2;
      *(int *)(iVar6 + 0x57) = iVar3;
      FUN_0e0886b6(iVar1 + uVar4 * 0x44 + 0x1f,0,0x38);
      uVar2 = FUN_0e08060a(DAT_0e06f56c,0x15a,0);
      *(undefined2 *)(iVar6 + 0x5b) = uVar2;
      uVar4 = (param_2 & 0x7ffffff) >> 0xb;
      if ((param_2 & 0x7ff) != 0) {
        uVar4 = uVar4 + 1 & 0xffff;
        param_2 = ((param_2 >> 0xb) + 1) * 0x800;
      }
      iVar6 = iVar1 + (iVar3 - 0x1a9000U >> 0x10) * 4;
      for (uVar5 = 0; (uVar5 & 0xffff) < uVar4; uVar5 = uVar5 + 1) {
        *(uint *)(iVar6 + 8) =
             *(uint *)(iVar6 + 8) & ~(1 << (((iVar3 - 0x1a9000U & 0xffff) >> 0xb) + uVar5 & 0xff));
        FUN_0e06e704();
      }
      *(uint *)(iVar1 + 4) = *(int *)(iVar1 + 4) - param_2;
      iVar3 = DAT_0e06f56c;
      *(int *)(iVar1 + 0x14) = *(int *)(iVar1 + 0x14) + 1;
      uVar2 = FUN_0e08060a(iVar3,0x15a,0);
      *(undefined2 *)(iVar1 + 0x56a) = uVar2;
      FUN_0e0886b6(DAT_0e06f570,0xff,0x800);
      FUN_0e07381c(0x20,0);
      return 1;
    }
    FUN_0e06ee80();
  }
  return 0;
}

