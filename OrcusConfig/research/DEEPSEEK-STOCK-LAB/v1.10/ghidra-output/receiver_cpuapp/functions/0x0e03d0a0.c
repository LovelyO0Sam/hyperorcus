
uint FUN_0e03d0a0(uint *param_1,int param_2,uint param_3)

{
  int iVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  uint uVar5;
  uint uVar6;
  uint uVar7;
  uint uVar8;
  uint local_38 [2];
  byte local_30;
  uint local_2c;
  
  iVar1 = DAT_0e03d1e4;
  iVar4 = 0;
  do {
    if (param_2 <= iVar4) {
      return param_3;
    }
    uVar5 = param_1[1];
    if (uVar5 != 0) {
      if (uVar5 < 0x20) {
        return 0xffffffea;
      }
      if ((uVar5 & 0x1f) != 0) {
        return 0xffffffea;
      }
      uVar7 = *param_1;
      if ((uVar7 & 0x1f) != 0) {
        return 0xffffffea;
      }
      uVar2 = FUN_0e0423de(uVar7);
      uVar5 = FUN_0e0423de(uVar5 + uVar7 + -1);
      if (uVar2 != uVar5) {
        return 0xffffffea;
      }
      if (uVar2 == 0xffffffea) {
        return 0xffffffea;
      }
      if ((int)param_3 <= (int)uVar2) {
        return 0xffffffea;
      }
      *(uint *)(iVar1 + 0x98) = uVar2;
      *(uint *)(iVar1 + 0x98) = uVar2;
      uVar8 = *(uint *)(iVar1 + 0xa0) | 0x1f;
      uVar7 = *param_1;
      uVar5 = param_1[1];
      uVar6 = (uVar5 + uVar7) - 1;
      if ((*(uint *)(iVar1 + 0x9c) & 0xffffffe0) == uVar7) {
        if (uVar8 == uVar6) {
          FUN_0e0423f0(uVar2 & 0xff,param_1);
          goto LAB_0e03d130;
        }
        *(uint *)(iVar1 + 0x98) = uVar2;
        *(uint *)(iVar1 + 0x9c) = *(uint *)(iVar1 + 0x9c) & 0x1f | uVar5 + uVar7 & 0xffffffe0;
LAB_0e03d152:
        iVar3 = FUN_0e0423f0(param_3 & 0xff,param_1);
      }
      else {
        *(uint *)(iVar1 + 0x98) = uVar2;
        *(uint *)(iVar1 + 0xa0) = uVar7 - 1 & 0xffffffe0 | *(uint *)(iVar1 + 0xa0) & 0x1f;
        if (uVar8 == uVar6) goto LAB_0e03d152;
        iVar3 = FUN_0e0423f0(param_3 & 0xff,param_1);
        if (iVar3 == -0x16) {
          return 0xffffffea;
        }
        *(uint *)(iVar1 + 0x98) = uVar2;
        local_30 = (byte)*(undefined4 *)(iVar1 + 0x9c) & 0x1f |
                   (byte)((*(uint *)(iVar1 + 0xa0) >> 1 & 7) << 5);
        local_38[0] = *param_1 + param_1[1];
        local_2c = ((local_38[0] & 0xffffffe0) + (uVar8 - 1)) - uVar6 & 0xffffffe0;
        iVar3 = FUN_0e03d07c(iVar3 + 1U & 0xff,local_38);
      }
      if (iVar3 == -0x16) {
        return 0xffffffea;
      }
      param_3 = iVar3 + 1;
    }
LAB_0e03d130:
    iVar4 = iVar4 + 1;
    param_1 = param_1 + 3;
  } while( true );
}

