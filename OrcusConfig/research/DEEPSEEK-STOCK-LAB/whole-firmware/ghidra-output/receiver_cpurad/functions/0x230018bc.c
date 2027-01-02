
undefined4 FUN_230018bc(int param_1,undefined4 *param_2,uint param_3)

{
  int iVar1;
  uint uVar2;
  uint uVar3;
  ushort uVar4;
  uint uVar5;
  byte local_38;
  undefined1 uStack_37;
  undefined4 local_36;
  undefined4 local_32;
  char local_2a;
  
  if (param_2 == (undefined4 *)0x0) {
LAB_230018cc:
    return 0;
  }
  switch(param_1) {
  case 2:
    thunk_FUN_0e0c2814(&uStack_37,0,0xf);
    local_36 = *param_2;
    local_32 = param_2[1];
    local_38 = 3;
    local_2a = '\n';
    iVar1 = FUN_23001bc0(2,&local_38,0x10);
    if (iVar1 == 0) {
      return 0;
    }
    goto LAB_2300198a;
  case 3:
    uVar3 = 8;
    param_1 = 5;
    break;
  case 4:
  case 6:
    uVar3 = 8;
    break;
  case 5:
    uVar3 = 0xc;
    param_1 = 1;
    break;
  case 7:
    uVar3 = 0xc;
    break;
  default:
    goto LAB_230018cc;
  }
  uVar4 = 0;
  uVar2 = ((param_3 + uVar3) - 1) / uVar3 - 1 & 0xffff;
  do {
    thunk_FUN_0e0c2814(&uStack_37,0,0xf);
    if (uVar4 == uVar2) {
      thunk_FUN_0e0c27fa(&local_36,param_2,param_3);
      local_38 = (byte)param_1 | 0x80;
      uVar5 = param_3;
    }
    else {
      local_38 = (byte)param_1;
      thunk_FUN_0e0c27fa(&local_36,param_2,uVar3);
      uVar5 = uVar3;
    }
    local_2a = (char)uVar5 + '\x02';
    iVar1 = FUN_23001bc0(4,&local_38,0x10);
    if (iVar1 == 0) {
      return 0;
    }
    uVar4 = uVar4 + 1;
    param_2 = (undefined4 *)((int)param_2 + uVar5);
    param_3 = param_3 - uVar5 & 0xffff;
  } while (uVar4 <= uVar2);
  if (param_1 != 4) {
LAB_2300198a:
    thunk_FUN_0e0b270c();
  }
  return 1;
}

