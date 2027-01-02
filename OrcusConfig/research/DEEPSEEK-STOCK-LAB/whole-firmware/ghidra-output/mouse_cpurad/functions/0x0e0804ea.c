
int FUN_0e0804ea(uint param_1)

{
  bool bVar1;
  
  if (param_1 < 0xb) {
    switch(param_1) {
    case 1:
    case 2:
    case 3:
    case 4:
    case 5:
    case 6:
    case 7:
    case 8:
    case 9:
    case 10:
      break;
    default:
      param_1 = 0;
    }
  }
  else if (param_1 != 0xf4) {
    if (param_1 < 0xf5) {
      if ((param_1 == 0xec) || (param_1 == 0xf0)) goto switchD_0e0804f4_caseD_1;
      bVar1 = param_1 == 0xd8;
    }
    else {
      if (param_1 == 0xf8) goto switchD_0e0804f4_caseD_1;
      bVar1 = param_1 == 0xfc;
    }
    if (!bVar1) {
      param_1 = 0xff;
    }
  }
switchD_0e0804f4_caseD_1:
  return (int)(char)param_1;
}

